from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

from deep_translator import GoogleTranslator  # type: ignore

from ..core.model import ModelProvider
from ..core.config import Config


class TranscriptionService:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.model = ModelProvider.instance().model

    def _accumulate(self, seg_iter) -> Tuple[str, List[Dict[str, Any]]]:
        text = ""
        segs: List[Dict[str, Any]] = []
        for seg in seg_iter:
            segs.append({"id": seg.id, "start": seg.start, "end": seg.end, "text": seg.text})
            text += seg.text + " "
        return text.strip(), segs

    def transcribe_file(
        self,
        file_path: str,
        *,
        task: str = "transcribe",
        language: Optional[str] = None,
        initial_prompt: Optional[str] = None,
        vad_filter: bool = True,
    ) -> Dict[str, Any]:
        start = time.time()
        seg_iter, info = self.model.transcribe(
            file_path,
            task=task,
            language=language,
            vad_filter=vad_filter,
            vad_parameters=self.config.vad_parameters,
            initial_prompt=initial_prompt,
            beam_size=self.config.beam_size,
            best_of=self.config.best_of,
        )
        text, segs = self._accumulate(seg_iter)
        elapsed = time.time() - start
        return {
            "text": text,
            "segments": segs,
            "info": {
                "language": getattr(info, "language", None),
                "duration": getattr(info, "duration", None),
                "time": elapsed,
            },
        }

    def transcribe_both_conditional(
        self,
        file_path: str,
        *,
        language: Optional[str] = None,
        initial_prompt: Optional[str] = None,
        vad_filter: bool = True,
        force_fa: bool = False,
    ) -> Dict[str, Any]:
        # First (original)
        lang_for_first = "fa" if force_fa else language
        original = self.transcribe_file(
            file_path,
            task="transcribe",
            language=lang_for_first,
            initial_prompt=initial_prompt,
            vad_filter=vad_filter,
        )

        detected_lang = original["info"].get("language")

        # Second (conditional translation)
        if detected_lang == "fa":
            # Translate to English using Whisper
            start2 = time.time()
            seg_iter2, _ = self.model.transcribe(
                file_path,
                task="translate",
                language=None,
                vad_filter=vad_filter,
                vad_parameters=self.config.vad_parameters,
                initial_prompt=initial_prompt,
                beam_size=self.config.beam_size,
                best_of=self.config.best_of,
            )
            text2, segs2 = self._accumulate(seg_iter2)
            elapsed2 = time.time() - start2
            translation = {
                "text": text2,
                "segments": segs2,
                "info": {"target": "en", "method": "whisper-translate", "time": elapsed2},
            }
        else:
            # Translate to Persian using GoogleTranslator
            start2 = time.time()
            method = "deep-translator-google"
            try:
                translated_text = GoogleTranslator(source="auto", target="fa").translate(original["text"]) if original["text"] else ""
            except Exception as te:  # pragma: no cover - non-critical
                translated_text = ""
                method = f"translation-error: {te}"
            elapsed2 = time.time() - start2
            translation = {
                "text": translated_text,
                "segments": [],
                "info": {"target": "fa", "method": method, "time": elapsed2},
            }

        return {"transcription": original, "translation": translation}
