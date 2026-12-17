# Meera Voice Setup

Voice is set up as a **local browser demo**. It uses:

- **STT:** browser Web Speech API (Chrome/Edge microphone; text input also works)
- **Dialogue:** final Rasa model over REST on port `5006`
- **TTS:** local Qwen3-TTS on port `8001`
- **UI/proxy:** `voice/demo_server.py` on port `7860`

This path needs no Azure or Deepgram speech key. Azure Inspector voice remains
optional and is not active because `AZURE_SPEECH_API_KEY` is empty.

## Why port 5006

The Rasa Inspector server was already listening on port `5005`, and `rasa inspect`
does not expose `/webhooks/rest/webhook`. The local voice demo therefore talks to a
separate REST server on `5006`. The Inspector process on `5005` was left untouched.

## Start

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\voice\start_voice_demo.ps1
```

Then:

1. Open `http://127.0.0.1:7860`.
2. Wait until the page pill reads `TTS: loaded (...)`.
3. Allow microphone access, or type a message and click **Send to Meera**.
4. Meera's text response is prefix-validated, then spoken by Qwen3-TTS.

Health endpoints:

- `http://127.0.0.1:8001/health`
- `http://127.0.0.1:7860/api/tts_health`
- `http://127.0.0.1:5006/status`

## Stop

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\voice\stop_voice_demo.ps1
```

The stop script uses graceful `Stop-Process` (no `-Force`) and only touches ports
`7860`, `8001`, and `5006`. It does not stop the Inspector on `5005`.

## Files

- `voice/demo_ui.html` — browser UI with mic, text, response, and audio player
- `voice/demo_server.py` — same-origin proxy; revalidates prefix before Rasa and TTS
- `voice/speech_validation.py` — deterministic prefix enforcement
- `voice/tts_server.py` — local Qwen3-TTS HTTP server
- `voice/qwen_engine.py` — Qwen3-TTS model wrapper
- `voice/voice_config.py` — model/voice/device configuration
- `voice/start_voice_demo.ps1` — one-command startup
- `voice/stop_voice_demo.ps1` — graceful shutdown

Fixes applied during setup:

- `voice/demo_server.py` now adds the project root to `sys.path`, so `-m voice.demo_server`
  works from any current directory.
- `voice/demo_ui.html` has an inline empty favicon to avoid a noisy 404 in the browser console.

## Verification performed

### Offline prefix validation

```powershell
.\.venv\Scripts\python.exe tests\test_voice_validation.py
```

Output:

```text
PASS: empty input
PASS: already prefixed
PASS: missing prefix
PASS: near-miss prefix normalized
PASS: duplicate prefix
ALL VOICE VALIDATION TESTS PASSED
```

### Service health

```text
TTS_HEALTH={"status":"ok","mode":"qwen","model_id":"Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice","model_loaded":true,"model_load_ms":25835,"device":"auto","language":"English"}
RASA_5006_STATUS={"model_file":"20261217-161124-zesty-function.tar.gz","model_id":"9623cfb9eed74a458864869cf0b2aa9f","num_active_training_jobs":0,"worker_pid":28648}
```

### Browser end-to-end check

Command:

```powershell
node C:\Users\saiki\.claude\skills\browser-automation\browser.mjs http://127.0.0.1:7860 --script C:\Users\saiki\AppData\Local\Temp\opencode\meera_voice_qa.mjs --timeout 240000
```

Result:

```json
{
  "response": "Peacock, Meera here. How can I assist you with your baggage today? Please let me know your booking number or the issue you are experiencing so I can help.",
  "meta": "Speech ready in ~87294 ms (includes network). Model: Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice",
  "error": "",
  "audioSrcReady": true,
  "ttsStatus": "TTS: loaded (Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice)",
  "rasaStatus": "Rasa: REST /webhooks/rest/webhook",
  "prefixOk": true,
  "speechReady": true
}
```

Console errors: `0`. Failed requests: `0`.

The DOM snapshot confirmed the heading, text input, mic/send/reset controls,
response pane, audio player, and live TTS/Rasa status pills. I could not visually
read the generated PNG in this environment, so layout was verified via the
accessibility tree and DOM evaluation rather than by inspecting the screenshot.

## Caveats

- The microphone path uses the browser's Web Speech API and requires browser mic
  permission. The headless QA run used the text-input path; live microphone audio
  was not simulated.
- First synthesis took about `87s` on this CPU-only local demo. The model itself
  loaded in about `26s`. This is suitable for a local demo, not production latency.
- Azure Inspector browser voice is still unavailable until `AZURE_SPEECH_API_KEY`
  is added to `.env` and the Inspector is restarted.
- Deepgram keys are empty and were not needed for this local voice path.
