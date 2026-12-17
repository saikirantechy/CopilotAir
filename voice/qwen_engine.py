"""Lazy Qwen3-TTS engine wrapper.

This module isolates Qwen/Torch imports so the Rasa project remains usable even
when the Qwen environment is not installed. It is intended to run inside the
separate `.venv-qwen-tts` environment.
"""

from __future__ import annotations

import io
import os
import time
from dataclasses import dataclass
from typing import Any, Optional

from .voice_config import QwenTTSConfig


@dataclass
class SynthesisResult:
    audio_bytes: bytes
    sample_rate: int
    format: str
    elapsed_ms: int
    model_id: str
    text: str


class QwenTTSEngine:
    def __init__(self, config: QwenTTSConfig | None = None) -> None:
        self.config = config or QwenTTSConfig()
        self._model: Any = None
        self._model_load_ms: Optional[int] = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def model_load_ms(self) -> Optional[int]:
        return self._model_load_ms

    def _resolve_device(self) -> str:
        device = self.config.device.strip().lower()
        if device != "auto":
            return device
        try:
            import torch  # type: ignore

            return "cuda" if torch.cuda.is_available() else "cpu"
        except Exception:
            return "cpu"

    def _resolve_dtype(self):
        import torch  # type: ignore

        dtype = self.config.dtype.strip().lower()
        if dtype == "float16":
            return torch.float16
        if dtype == "bfloat16":
            return torch.bfloat16
        if dtype == "float32":
            return torch.float32
        # auto
        device = self._resolve_device()
        if device == "cuda":
            return torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        return torch.float32

    def load(self) -> None:
        if self._model is not None:
            return
        start = time.perf_counter()
        from qwen_tts import Qwen3TTSModel  # type: ignore

        device = self._resolve_device()
        dtype = self._resolve_dtype()
        # qwen-tts API has evolved; try the most explicit constructor first.
        try:
            self._model = Qwen3TTSModel.from_pretrained(
                self.config.model_id,
                device_map=device if device != "cuda" else "auto",
                torch_dtype=dtype,
            )
        except TypeError:
            # Fallback for older/newer signatures.
            self._model = Qwen3TTSModel.from_pretrained(self.config.model_id)
        self._model_load_ms = int((time.perf_counter() - start) * 1000)

    def _ensure_loaded(self) -> None:
        if self._model is None:
            self.load()

    def synthesize(self, text: str) -> SynthesisResult:
        """Synthesize validated Meera text to WAV bytes."""
        self._ensure_loaded()
        assert self._model is not None
        model = self._model
        start = time.perf_counter()

        wavs = None
        sr = None
        language = self.config.language
        instruct = self.config.instruct
        speaker = self.config.speaker.strip() or None
        ref_audio = self.config.ref_audio_path.strip() or None
        ref_text = self.config.ref_text.strip() or None

        # Prefer explicit APIs based on configured model/capabilities.
        if ref_audio and hasattr(model, "generate_voice_clone"):
            # Base/clone path when an authorized reference is provided.
            prompt = None
            if hasattr(model, "create_voice_clone_prompt"):
                prompt = model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text or None)
                wavs, sr = model.generate_voice_clone(text=text, language=language, voice_clone_prompt=prompt)
            else:
                wavs, sr = model.generate_voice_clone(text=text, language=language, ref_audio=ref_audio, ref_text=ref_text or None)
        elif hasattr(model, "generate_voice_design") and "VoiceDesign" in self.config.model_id:
            wavs, sr = model.generate_voice_design(text=text, language=language, instruct=instruct)
        elif hasattr(model, "generate_custom_voice"):
            # CustomVoice models need a speaker id; pick configured or fall back to first known speaker.
            chosen = speaker
            if not chosen:
                # Common default in Qwen3-TTS examples; may be adjusted after inspection.
                chosen = "Sohee"
            wavs, sr = model.generate_custom_voice(text=text, language=language, speaker=chosen, instruct=instruct or None)
        elif hasattr(model, "generate"):
            # Generic fallback.
            wavs, sr = model.generate(text=text, language=language)
        else:
            raise RuntimeError(
                "Loaded Qwen model does not expose a supported generation method "
                "(expected generate_voice_design/generate_custom_voice/generate_voice_clone/generate)."
            )

        audio = _first_audio(wavs)
        sample_rate = int(sr) if sr is not None else 24000
        audio_bytes = _wav_bytes(audio, sample_rate)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return SynthesisResult(
            audio_bytes=audio_bytes,
            sample_rate=sample_rate,
            format="wav",
            elapsed_ms=elapsed_ms,
            model_id=self.config.model_id,
            text=text,
        )


def _first_audio(wavs: Any):
    # qwen-tts may return a list of numpy arrays or torch tensors.
    if wavs is None:
        raise RuntimeError("Qwen TTS returned no audio.")
    if isinstance(wavs, (list, tuple)):
        if not wavs:
            raise RuntimeError("Qwen TTS returned empty audio list.")
        return wavs[0]
    return wavs


def _wav_bytes(audio: Any, sample_rate: int) -> bytes:
    import numpy as np  # type: ignore
    import soundfile as sf  # type: ignore

    if hasattr(audio, "detach"):
        audio = audio.detach().cpu().numpy()
    arr = np.asarray(audio)
    # Ensure shape is (samples,) or (samples, channels)
    if arr.ndim > 1 and arr.shape[0] in (1, 2) and arr.shape[1] > arr.shape[0]:
        arr = arr.T
    buf = io.BytesIO()
    sf.write(buf, arr, samplerate=sample_rate, format="WAV")
    return buf.getvalue()
