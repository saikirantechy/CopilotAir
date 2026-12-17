r"""Small local HTTP server exposing Qwen3-TTS for Meera.

Run inside the separate Qwen environment:
  ..\.venv-qwen-tts\Scripts\python.exe -m voice.tts_server

Safe test mode (no model download):
  python -m voice.tts_server --mock

Endpoints:
  GET  /health
  POST /synthesize  {"text": "..."} -> audio/wav
"""

from __future__ import annotations

import argparse
import json
import math
import os
import struct
import wave
import io
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .speech_validation import validate_meera_response
from .voice_config import QwenTTSConfig

_ENGINE = None
_MOCK = False


def get_engine():
    global _ENGINE
    if _ENGINE is None:
        from .qwen_engine import QwenTTSEngine

        _ENGINE = QwenTTSEngine(QwenTTSConfig())
    return _ENGINE


def _mock_wav(text: str) -> bytes:
    """Generate a short audible placeholder WAV (no TTS model required)."""
    sample_rate = 22050
    duration_s = min(2.5, max(0.4, len(text) * 0.03))
    n = int(sample_rate * duration_s)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for i in range(n):
            # Simple pleasant two-tone beep to indicate audio path works.
            t = i / sample_rate
            freq = 440.0 if t < duration_s / 2 else 554.37
            val = int(12000 * math.sin(2 * math.pi * freq * t) * (1 - (i / n) * 0.6))
            wf.writeframes(struct.pack("<h", val))
    return buf.getvalue()


class Handler(BaseHTTPRequestHandler):
    server_version = "MeeraQwenTTS/0.1"

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, status: int, data: bytes, content_type: str, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            cfg = QwenTTSConfig()
            loaded = _MOCK or (_ENGINE is not None and _ENGINE.is_loaded)
            self._send_json(
                200,
                {
                    "status": "ok",
                    "mode": "mock" if _MOCK else "qwen",
                    "model_id": "mock" if _MOCK else cfg.model_id,
                    "model_loaded": loaded,
                    "model_load_ms": (0 if _MOCK else (_ENGINE.model_load_ms if _ENGINE else None)),
                    "device": cfg.device,
                    "language": cfg.language,
                },
            )
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/synthesize":
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            payload = json.loads(raw.decode("utf-8"))
            text = validate_meera_response(payload.get("text"))
            if _MOCK:
                audio = _mock_wav(text)
                self._send_bytes(
                    200,
                    audio,
                    "audio/wav",
                    headers={
                        "X-Meera-Validated-Text": text[:500],
                        "X-Meera-Model": "mock",
                        "X-Meera-Elapsed-Ms": "1",
                        "X-Meera-Sample-Rate": "22050",
                    },
                )
                return
            engine = get_engine()
            result = engine.synthesize(text)
            self._send_bytes(
                200,
                result.audio_bytes,
                "audio/wav",
                headers={
                    "X-Meera-Validated-Text": text[:500],
                    "X-Meera-Model": result.model_id,
                    "X-Meera-Elapsed-Ms": str(result.elapsed_ms),
                    "X-Meera-Sample-Rate": str(result.sample_rate),
                },
            )
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[tts] {self.address_string()} - {fmt % args}")


def main() -> None:
    global _MOCK
    parser = argparse.ArgumentParser(description="Meera Qwen TTS server")
    parser.add_argument("--mock", action="store_true", help="Run without model (safe audio-path test)")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args()
    _MOCK = args.mock

    cfg = QwenTTSConfig()
    host = args.host or cfg.host
    port = args.port or cfg.port
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Meera TTS server listening on http://{host}:{port}")
    print(f"Mode: {'MOCK (no model)' if _MOCK else 'Qwen'}")
    if not _MOCK:
        print(f"Model: {cfg.model_id}")
        if os.getenv("QWEN_TTS_EAGER_LOAD", "false").strip().lower() in {"1", "true", "yes"}:
            print("Eager-loading model...")
            get_engine().load()
            print("Model loaded.")
    print("Endpoints: GET /health, POST /synthesize")
    server.serve_forever()


if __name__ == "__main__":
    main()
