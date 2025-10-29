from fastapi import APIRouter

from ...core.config import Config
from ...core.model import ModelProvider

router = APIRouter()


@router.get("/health")
def health():
    config = Config()
    info = config.model_info()
    # Ensure model initialized
    try:
        _ = ModelProvider.instance().model
        info["model_loaded"] = True
    except AssertionError:
        info["model_loaded"] = False
    return {"status": "ok", "model": info}
