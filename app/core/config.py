import os
from typing import Dict, Any


class Config:
    def __init__(self) -> None:
        # Model
        self.model_name = os.getenv("WHISPER_MODEL", "small").strip()
        self.device = os.getenv("DEVICE", "cpu").strip()  # "cpu" or "cuda"
        self.compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8").strip()
        self.cpu_threads = int(os.getenv("CPU_THREADS", "4"))
        self.num_workers = int(os.getenv("NUM_WORKERS", "1"))

        # Decoding
        self.beam_size = int(os.getenv("BEAM_SIZE", "5"))
        self.best_of = int(os.getenv("BEST_OF", "5"))

        # VAD
        self.vad_parameters: Dict[str, Any] = {
            "min_silence_duration_ms": int(os.getenv("VAD_MIN_SILENCE_MS", "500")),
            "speech_pad_ms": int(os.getenv("VAD_SPEECH_PAD_MS", "200")),
        }

    def model_info(self) -> Dict[str, Any]:
        return {
            "name": self.model_name,
            "device": self.device,
            "compute_type": self.compute_type,
            "cpu_threads": self.cpu_threads,
            "num_workers": self.num_workers,
            "beam_size": self.beam_size,
            "best_of": self.best_of,
            "vad_parameters": self.vad_parameters,
        }
