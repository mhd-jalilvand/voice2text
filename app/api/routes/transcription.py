from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from ...core.config import Config
from ...core.model import ModelProvider
from ...services.transcriber import TranscriptionService
from ...utils.fileio import cleanup_temp, save_upload_to_temp

router = APIRouter()


def get_service() -> TranscriptionService:
    return TranscriptionService(Config())


@router.post("/transcribe")
async def transcribe(
    audio: UploadFile = File(..., description="Audio file to transcribe (wav/mp3/m4a/webm/ogg)"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'fa' for Persian). If omitted, auto-detect."),
    task: str = Form("transcribe", description="Either 'transcribe' or 'translate' (to English)."),
    initial_prompt: Optional[str] = Form(None, description="Optional initial prompt to guide the model."),
    vad_filter: bool = Form(True, description="Apply voice activity detection filter to reduce noise/silence."),
):
    # Ensure model is ready
    try:
        _ = ModelProvider.instance().model
    except AssertionError:
        raise HTTPException(status_code=503, detail="Model not loaded yet. Try again in a few seconds.")

    tmp_path: Optional[str] = None
    try:
        tmp_path = await save_upload_to_temp(audio)
        service = get_service()
        result = service.transcribe_file(
            tmp_path,
            task=task,
            language=language,
            initial_prompt=initial_prompt,
            vad_filter=vad_filter,
        )
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {e}")
    finally:
        cleanup_temp(tmp_path)


@router.post("/transcribe-both")
async def transcribe_both(
    audio: UploadFile = File(..., description="Audio file to transcribe (wav/mp3/m4a/webm/ogg)"),
    language: Optional[str] = Form(None, description="Language code (e.g., 'fa' for Persian). If omitted, auto-detect."),
    initial_prompt: Optional[str] = Form(None, description="Optional initial prompt to guide the model."),
    vad_filter: bool = Form(True, description="Apply voice activity detection filter to reduce noise/silence."),
    force_fa: bool = Form(False, description="Force input language to Persian for better accuracy."),
):
    try:
        _ = ModelProvider.instance().model
    except AssertionError:
        raise HTTPException(status_code=503, detail="Model not loaded yet. Try again in a few seconds.")

    tmp_path: Optional[str] = None
    try:
        tmp_path = await save_upload_to_temp(audio)
        service = get_service()
        result = service.transcribe_both_conditional(
            tmp_path,
            language=language,
            initial_prompt=initial_prompt,
            vad_filter=vad_filter,
            force_fa=force_fa,
        )
        return JSONResponse(content={**result, "model": Config().model_info()})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {e}")
    finally:
        cleanup_temp(tmp_path)
