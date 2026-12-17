"""Configuration for the local Qwen3-TTS voice service."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class QwenTTSConfig:
    model_id: str = os.getenv("QWEN_TTS_MODEL", "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice")
    language: str = os.getenv("QWEN_TTS_LANGUAGE", "English")
    device: str = os.getenv("QWEN_TTS_DEVICE", "auto")  # auto|cpu|cuda
    dtype: str = os.getenv("QWEN_TTS_DTYPE", "auto")  # auto|float16|bfloat16|float32
    streaming: bool = _env_bool("QWEN_TTS_STREAMING", False)
    host: str = os.getenv("QWEN_TTS_HOST", "127.0.0.1")
    port: int = int(os.getenv("QWEN_TTS_PORT", "8001"))
    # Voice design / character settings
    speaker: str = os.getenv("QWEN_TTS_SPEAKER", "")
    instruct: str = os.getenv(
        "QWEN_TTS_INSTRUCT",
        (
            "A professional Indian female airport customer-support representative in her late twenties "
            "or thirties. Warm, composed and empathetic. Clear conversational English with an Indian "
            "English accent preference. Medium vocal pitch, smooth articulation, natural rhythm and "
            "measured speaking speed. Reassuring and confident, not overly cheerful, not robotic."
        ),
    )
    # Optional consistent-voice cloning (only use authorized recordings)
    ref_audio_path: str = os.getenv("QWEN_TTS_REF_AUDIO", "")
    ref_text: str = os.getenv("QWEN_TTS_REF_TEXT", "")


@dataclass(frozen=True)
class STTConfig:
    provider: str = os.getenv("STT_PROVIDER", "browser")  # browser|faster_whisper
    faster_whisper_model: str = os.getenv("FASTER_WHISPER_MODEL", "small")
    faster_whisper_device: str = os.getenv("FASTER_WHISPER_DEVICE", "auto")
