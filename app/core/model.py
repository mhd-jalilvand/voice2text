from __future__ import annotations

from typing import Optional

from faster_whisper import WhisperModel

from .config import Config


class ModelProvider:
    _instance: Optional[ModelProvider] = None

    def __init__(self, config: Config) -> None:
        self.config = config
        self.model = WhisperModel(
            config.model_name,
            device=config.device,
            compute_type=config.compute_type,
            cpu_threads=config.cpu_threads,
            num_workers=config.num_workers,
        )

    @classmethod
    def init(cls, config: Config) -> None:
        cls._instance = ModelProvider(config)

    @classmethod
    def instance(cls) -> "ModelProvider":
        assert cls._instance is not None, "ModelProvider not initialized"
        return cls._instance
