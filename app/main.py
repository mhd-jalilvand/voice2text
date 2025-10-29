from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes.health import router as health_router
from .api.routes.transcription import router as transcription_router
from .api.routes.ui import router as ui_router
from .core.config import Config
from .core.model import ModelProvider


app = FastAPI(title="voice2text", version="0.2.0")

app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
        # Initialize model provider once
        cfg = Config()
        ModelProvider.init(cfg)


# Routers
app.include_router(health_router)
app.include_router(transcription_router)
app.include_router(ui_router)
