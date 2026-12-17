# Meera Voice Architecture

## Design goals

CopilotAir keeps conversation decisions in Rasa and treats speech as an interface concern. Qwen3-TTS cannot independently create baggage responses, call passenger tools, or change conversation state.

## Request flow

1. A passenger types in the browser or uses the browser Web Speech API to produce a transcript.
2. `voice/demo_server.py` forwards the message to the Rasa REST webhook on port `5006`.
3. Rasa Mantle applies Meera's persona and rules, optionally invoking the read-only baggage lookup skill.
4. Rasa hooks normalize outgoing text and provide a safe prefixed fallback for empty model completions.
5. The demo proxy validates returned text again before displaying it.
6. The browser sends the exact validated response to the local TTS endpoint.
7. `voice/tts_server.py` validates the prefix once more and calls `voice/qwen_engine.py`.
8. Qwen3-TTS returns WAV audio, which the browser plays without sending passenger audio to the TTS service.

## Components

| File | Role |
| --- | --- |
| `agent.yml` | Meera identity, conversation rules, and passenger-specific safety guidance |
| `integrations.yml` | Gemini model group, REST channel, and optional Inspector voice configuration |
| `hooks.py` | Outgoing-prefix enforcement, reasoning-token allowance, and empty-response fallback |
| `skills/baggage_lookup/tools.py` | Official passenger fixtures and read-only booking lookup |
| `voice/speech_validation.py` | Shared deterministic response-prefix validator |
| `voice/demo_server.py` | Static UI hosting and same-origin Rasa/TTS proxy |
| `voice/demo_ui.html` | Microphone, transcript, response, audio, replay, and status controls |
| `voice/tts_server.py` | Local `/health` and `/synthesize` endpoints, including safe mock mode |
| `voice/qwen_engine.py` | Lazy model loading and synthesis adapter |
| `voice/voice_config.py` | Environment-based model, device, voice, and STT settings |
| `voice/stt_provider.py` | Optional faster-whisper adapter; browser STT remains the default demo path |

## Prefix enforcement layers

The required string is `Peacock, Meera here.`

1. **Persona and responses:** instruct the model and override system errors.
2. **Rasa hooks:** normalize outgoing assistant messages, including empty completions.
3. **Demo proxy:** validate every returned Rasa text message.
4. **TTS server:** validate immediately before speech generation.
5. **Browser:** apply a final display fallback if no usable response arrives.

The layers are intentionally defensive. Offline tests exercise the shared validator directly.

## Ports and process isolation

| Process | Port | Python environment |
| --- | ---: | --- |
| Optional Rasa Inspector | 5005 | Project `.venv` |
| Rasa REST for voice demo | 5006 | Project `.venv` |
| Qwen3-TTS server | 8001 | Separate `..\.venv-qwen-tts` |
| Browser demo and proxy | 7860 | Project `.venv` |

The Rasa and Qwen environments are separate so PyTorch, Transformers, and audio dependencies cannot destabilize the Rasa installation.

## Data boundaries

- Passenger fixtures are local static data.
- The browser UI sends text, not microphone recordings, to Rasa.
- The local TTS server receives assistant response text only.
- `.env` is excluded from Git and must never be embedded in the frontend.
- Hugging Face model downloads occur in the separate speech environment's normal cache and are not served by the UI.

## Latency and reliability

CPU synthesis is slow. The demo favors reliable non-streaming WAV generation over claiming unmeasured streaming performance. Model load time, synthesis time, and browser end-to-end observations are recorded in `docs/QWEN3_TTS_SETUP.md` and `docs/VOICE_SETUP.md`.

For GPU use, verify CUDA, PyTorch, VRAM, and disk compatibility before changing the speech environment. FlashAttention is optional and is not installed by the verified CPU setup.
