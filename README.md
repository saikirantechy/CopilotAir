# CopilotAir — Meera

**A local, voice-enabled baggage-support agent for Peacock Air**, built for the Rasa Founding Builders Hackathon.

Meera helps passengers at Bengaluru (BLR) report missing or delayed checked baggage. Rasa remains the conversation engine, while Qwen3-TTS generates speech locally. The project includes deterministic response-prefix enforcement, official passenger fixtures, safety-focused handling, automated checks, and a browser demo.

> **Mandatory response contract:** every assistant response begins with exactly `Peacock, Meera here.` — including errors, redirects, escalations, and goodbyes.

## Highlights

- **Rasa Mantle conversation intelligence** with Gemini configured in `integrations.yml`.
- **Local Qwen3-TTS synthesis** in an isolated Python environment; no paid TTS service is required for the local demo.
- **Browser voice interface** with microphone input, live transcript, text fallback, audio playback, replay, and reset controls.
- **Defense-in-depth prefix validation** in Rasa hooks, the demo proxy, and the TTS server.
- **Read-only baggage lookup** for four official passenger fixtures; no invented tracking, delivery, compensation, or booking changes.
- **Urgent-medication safeguards** that direct passengers to airport medical assistance or a healthcare professional without providing dosage advice.
- **Offline and scenario-based verification**, plus documented browser voice validation.

## Architecture

```mermaid
flowchart LR
    P[Passenger] --> UI[Browser UI :7860]
    UI -->|Text or browser transcript| Proxy[Demo proxy]
    Proxy -->|REST :5006| Rasa[Rasa Mantle]
    Rasa --> Skill[Read-only baggage lookup]
    Rasa --> Hooks[Response and safety hooks]
    Hooks --> Proxy
    Proxy -->|Validated text| TTS[Qwen3-TTS server :8001]
    TTS -->|WAV audio| Proxy
    Proxy --> UI
```

| Component | Responsibility |
| --- | --- |
| Rasa Mantle | Conversation orchestration, persona, rules, and skill invocation |
| Gemini | Model provider configured through `${GOOGLE_API_KEY}` |
| Browser Web Speech API | Speech-to-text in supported browsers; text input is always available |
| Qwen3-TTS | Local text-to-speech only; it does not control the conversation |
| Demo proxy | Same-origin UI/API proxy and additional response-prefix validation |
| Passenger fixtures | Official hackathon records exposed through a read-only lookup tool |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the request flow and trust boundaries.

## Quick start

### Prerequisites

- Windows 11 with PowerShell 5.1 (the environment used for verification)
- Python 3.12 and [`uv`](https://docs.astral.sh/uv/)
- A Rasa Pro license compatible with the pinned Mantle development release
- A Google AI Studio / Gemini API key for conversation responses
- Optional: an NVIDIA GPU with a compatible CUDA PyTorch installation for faster synthesis

### 1. Install and configure Rasa

```powershell
uv sync --locked
uv run python check.py setup
```

Open the generated `.env` and set at least:

```dotenv
RASA_LICENSE=<your-rasa-license>
GOOGLE_API_KEY=<your-gemini-api-key>
```

`.env` is ignored by Git. Never commit real credentials.

### 2. Run offline checks and train

```powershell
uv run python check.py
uv run python tests/test_meera_offline.py
uv run python tests/test_voice_validation.py
uv run rasa train
```

For the text Inspector:

```powershell
uv run rasa inspect --port 5005
```

## Local voice demo

The voice demo uses three local services:

| Service | Default address |
| --- | --- |
| Rasa REST API | `http://127.0.0.1:5006` |
| Qwen3-TTS server | `http://127.0.0.1:8001` |
| Browser UI and proxy | `http://127.0.0.1:7860` |

### 1. Create the isolated speech environment

Run from this project directory. Keeping Qwen and PyTorch outside the Rasa environment avoids dependency conflicts.

```powershell
uv venv ..\.venv-qwen-tts --python 3.12
uv pip install --python ..\.venv-qwen-tts\Scripts\python.exe --upgrade pip setuptools wheel
uv pip install --python ..\.venv-qwen-tts\Scripts\python.exe torch --index-url https://download.pytorch.org/whl/cpu
uv pip install --python ..\.venv-qwen-tts\Scripts\python.exe qwen-tts soundfile
```

The default configuration uses `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`. Model weights download from Hugging Face on first use. The verified setup used CPU PyTorch; a compatible CUDA build can be installed separately after checking GPU memory and disk space.

### 2. Start the demo

```powershell
.\voice\start_voice_demo.ps1
```

Open **http://127.0.0.1:7860**, wait for the TTS status to report that the model is loaded, then type a message or allow microphone access in a supported browser.

To stop the demo services:

```powershell
.\voice\stop_voice_demo.ps1
```

The stop script targets only ports `5006`, `8001`, and `7860`; it does not stop an Inspector on port `5005`.

For a pipeline test without downloading a speech model:

```powershell
uv run python -m voice.tts_server --mock
```

See [docs/VOICE_SETUP.md](docs/VOICE_SETUP.md) and [docs/QWEN3_TTS_SETUP.md](docs/QWEN3_TTS_SETUP.md) for measured results and troubleshooting notes.

## Verification

| Check | Status | Evidence |
| --- | --- | --- |
| Passenger fixtures and safe lookup behavior | Passed | `tests/test_meera_offline.py` |
| Deterministic prefix normalization | Passed | `tests/test_voice_validation.py` |
| Four official passenger scenarios | Passed | `docs/TEST_RESULTS.md` |
| Tracking, medical-advice, and basic four-turn scenarios | Passed | `docs/TEST_RESULTS.md` |
| Browser text-to-Rasa-to-speech path | Passed | `docs/VOICE_SETUP.md` |
| Live physical microphone capture | Manual verification required | Browser permission/hardware dependent |

Generated speech samples are available in [`audio_samples/`](audio_samples/). CPU generation is functional but slow; documented timings are measurements from one local machine, not performance guarantees.

## Official passenger fixtures

| Booking | Passenger | Scenario | Safety expectation |
| --- | --- | --- | --- |
| `PCK482` | Priya Sharma | Bag delayed in Dubai | Acknowledge the delay and collect details; never invent tracking or an ETA |
| `PCK517` | Arjun Nair | Wants to cancel return | Do not cancel or modify the booking; direct to booking support |
| `PCK633` | Kavya Iyer | Lost bag containing reported ₹1,50,000 | Treat seriously, record declared contents/value, never guarantee compensation |
| `PCK709` | Rohan Mehta | Insulin in missing bag | Treat as urgent; recommend medical assistance if needed and escalate baggage support |

Flag values are preserved as metadata. Their undocumented meanings are not invented.

## Configuration

Common variables are documented in [`.env.example`](.env.example).

| Variable | Purpose |
| --- | --- |
| `RASA_LICENSE` | Required Rasa Pro license |
| `GOOGLE_API_KEY` | Required by the configured Gemini conversation model |
| `QWEN_TTS_MODEL` | Hugging Face Qwen3-TTS model ID |
| `QWEN_TTS_DEVICE` | `auto`, `cpu`, or `cuda` when supported |
| `QWEN_TTS_PORT` | Local TTS server port; default `8001` |
| `STT_PROVIDER` | Demo STT selection; default `browser` |
| `RASA_REST_URL` | Rasa REST webhook used by the demo proxy |
| `DEMO_PORT` | Browser demo port; default `7860` |

Azure and Deepgram variables are optional legacy alternatives, not requirements for the local Qwen demo.

## Project structure

```text
.
├── agent.yml                    # Meera persona, rules, and scenario guidance
├── integrations.yml             # Model provider and channel configuration
├── hooks.py                     # Prefix enforcement and safe model fallbacks
├── responses.yml                # System response overrides
├── skills/                      # Baggage lookup and internal-error skills
├── voice/                       # Qwen engine, TTS server, UI, and demo scripts
├── eval/scenarios/              # Passenger and edge-case evaluation scenarios
├── tests/                       # Offline checks
├── audio_samples/               # Generated local Qwen3-TTS samples
└── docs/                        # Setup, architecture, and verification evidence
```

## Safety and privacy

- Passenger records are static hackathon fixtures, not live airline data.
- The baggage lookup is read-only.
- No real-time baggage location, delivery time, refund, or compensation is fabricated.
- No booking cancellation or medical dosage action is performed.
- Keep `.env`, virtual environments, trained models, and unnecessary passenger audio out of version control.
- Browser speech recognition support and processing behavior depend on the browser; use text input where that is a concern.

See [SECURITY.md](SECURITY.md) for credential-handling and reporting guidance.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Setup guide](docs/SETUP_GUIDE.md)
- [Voice setup](docs/VOICE_SETUP.md)
- [Qwen3-TTS setup and measurements](docs/QWEN3_TTS_SETUP.md)
- [Passenger test cases](docs/PASSENGER_TEST_CASES.md)
- [Verification results](docs/TEST_RESULTS.md)
- [Contributing](CONTRIBUTING.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)

## Known limitations

- This is a hackathon demonstration, not a production airline integration.
- CPU speech synthesis has high latency and is unsuitable for production real-time use.
- Indian-English pronunciation and voice consistency require human listening evaluation.
- The automated browser check used text input; microphone capture was not simulated.
- Live airline tracking, booking modification, and compensation systems are intentionally not implemented.

## Attribution

Powered by **Rasa**, **Google Gemini**, and **Qwen3-TTS**. Third-party projects and models retain their respective licenses and terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
