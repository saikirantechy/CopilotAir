"""Local demo server for Meera voice UI.

Serves the static demo UI and proxies requests to Rasa REST and Qwen TTS server.
This avoids browser CORS issues and enforces prefix validation before TTS.

Run (from rasa-first-agent project dir, system/venv python is fine):
  python voice/demo_server.py

Environment:
  RASA_REST_URL (default http://127.0.0.1:5005/webhooks/rest/webhook)
  TTS_SERVER_URL (default http://127.0.0.1:8001)
  DEMO_PORT (default 7860)
"""

from __future__ import annotations

import json
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from voice.speech_validation import validate_meera_response

UI_PATH = ROOT / "demo_ui.html"
RASA_REST_URL = os.getenv("RASA_REST_URL", "http://127.0.0.1:5005/webhooks/rest/webhook")
TTS_SERVER_URL = os.getenv("TTS_SERVER_URL", "http://127.0.0.1:8001").rstrip("/")
DEMO_PORT = int(os.getenv("DEMO_PORT", "7860"))


class Handler(BaseHTTPRequestHandler):
    server_version = "MeeraDemo/0.1"

    def _send(self, status: int, body: bytes, content_type: str, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _proxy_json(self, url: str, payload: dict) -> tuple[int, bytes]:
        req = Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urlopen(req, timeout=120) as resp:
                return resp.status, resp.read()
        except HTTPError as e:
            return e.code, e.read()
        except URLError as e:
            return 502, json.dumps({"error": str(e)}).encode("utf-8")

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", "/index.html"):
            html = UI_PATH.read_bytes()
            self._send(200, html, "text/html; charset=utf-8")
            return
        if self.path == "/api/tts_health":
            try:
                with urlopen(f"{TTS_SERVER_URL}/health", timeout=10) as resp:
                    body = resp.read()
                    self._send(resp.status, body, "application/json; charset=utf-8")
                    return
            except Exception as e:
                self._send_json(503, {"status": "unavailable", "error": str(e), "model_id": None, "model_loaded": False})
                return
        self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path == "/api/rasa":
            payload = self._read_json()
            status, body = self._proxy_json(RASA_REST_URL, payload)
            # Validate prefix on every text message returned by Rasa (defense in depth).
            if status == 200:
                try:
                    data = json.loads(body.decode("utf-8"))
                    if isinstance(data, list):
                        for msg in data:
                            if isinstance(msg, dict) and isinstance(msg.get("text"), str):
                                msg["text"] = validate_meera_response(msg["text"])
                        body = json.dumps(data).encode("utf-8")
                except Exception:
                    pass
            self._send(status, body, "application/json; charset=utf-8")
            return

        if self.path == "/api/tts":
            payload = self._read_json()
            text = validate_meera_response(payload.get("text"))
            req = Request(
                f"{TTS_SERVER_URL}/synthesize",
                data=json.dumps({"text": text}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urlopen(req, timeout=300) as resp:
                    audio = resp.read()
                    headers = {
                        "X-Meera-Model": resp.headers.get("X-Meera-Model", ""),
                        "X-Meera-Elapsed-Ms": resp.headers.get("X-Meera-Elapsed-Ms", ""),
                        "X-Meera-Sample-Rate": resp.headers.get("X-Meera-Sample-Rate", ""),
                    }
                    self._send(200, audio, "audio/wav", headers=headers)
                    return
            except HTTPError as e:
                self._send(e.code, e.read(), "application/json; charset=utf-8")
                return
            except URLError as e:
                self._send_json(502, {"error": str(e)})
                return

        self._send_json(404, {"error": "not found"})

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[demo] {self.address_string()} - {fmt % args}")


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", DEMO_PORT), Handler)
    print(f"Meera demo UI: http://127.0.0.1:{DEMO_PORT}")
    print(f"Proxying Rasa: {RASA_REST_URL}")
    print(f"Proxying TTS:  {TTS_SERVER_URL}")
    server.serve_forever()


if __name__ == "__main__":
    main()
