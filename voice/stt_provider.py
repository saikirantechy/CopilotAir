"""STT provider selection.

Primary demo path: browser Web Speech API (handled in the web UI).
Optional local fallback: faster-whisper (requires separate install).
"""

from __future__ import annotations

from dataclasses import dataclass

from .voice_config import STTConfig


@dataclass
class TranscriptResult:
    text: str
    provider: str
    language: str | None = None


class FasterWhisperSTT:
    def __init__(self, config: STTConfig | None = None) -> None:
        self.config = config or STTConfig()
        self._model = None

    def load(self) -> None:
        if self._model is not None:
            return
        from faster_whisper import WhisperModel  # type: ignore

        device = self.config.faster_whisper_device
        if device == "auto":
            try:
                import torch  # type: ignore

                device = "cuda" if torch.cuda.is_available() else "cpu"
            except Exception:
                device = "cpu"
        compute_type = "int8" if device == "cpu" else "float16"
        self._model = WhisperModel(self.config.faster_whisper_model, device=device, compute_type=compute_type)

    def transcribe(self, audio_path: str, language: str | None = "en") -> TranscriptResult:
        self.load()
        assert self._model is not None
        segments, _info = self._model.transcribe(audio_path, language=language)
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return TranscriptResult(text=text, provider="faster_whisper", language=language)
