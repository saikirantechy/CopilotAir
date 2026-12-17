# Qwen3-TTS Setup (Meera / Peacock Air)

## Status (tested locally)
- **Installed (separate env):** `C:\Dev\rasa-first-agent\.venv-qwen-tts` (Python 3.12.13)
- **Packages:** `qwen-tts`, `soundfile`, `torch==2.16.0+cpu`, `torchaudio==2.11.1+cpu`
- **Model tested:** `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice` (downloaded on first load into HF cache)
- **Device tested:** CPU (RTX 4060 Laptop GPU present, but CUDA torch not installed; Ollama was using GPU during audit)

## Measured results (CPU, cached after first download)
- Model load (first run, includes download): ~470s
- Model load (cached): ~22s
- Sample generation (24 kHz WAV, prefix-validated text):
  - `audio_samples/01_greeting.wav` — 53.7s
  - `audio_samples/02_delayed_baggage.wav` — 112.2s
  - `audio_samples/03_insulin_urgent.wav` — 188.8s
  - `audio_samples/04_valuable_bag_lost.wav` — 209.3s

> CPU works but is slow for live demo. For better latency, install a CUDA-compatible PyTorch build in `.venv-qwen-tts` and free GPU VRAM.

## Run (real local voice)
1. Start Rasa (brain):
   ```powershell
   cd C:\Dev\rasa-first-agent\rasa-first-agent
   .\.venv\Scripts\rasa.exe run --enable-api --cors "*" --port 5005
   ```
2. Start Qwen TTS server (separate env):
   ```powershell
   cd C:\Dev\rasa-first-agent\rasa-first-agent
   $env:QWEN_TTS_MODEL="Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice"
   $env:QWEN_TTS_DEVICE="cpu"   # or cuda after CUDA torch install
   ..\.venv-qwen-tts\Scripts\python.exe -m voice.tts_server
   ```
3. Start demo UI/proxy:
   ```powershell
   cd C:\Dev\rasa-first-agent\rasa-first-agent
   .\.venv\Scripts\python.exe -m voice.demo_server
   # open http://127.0.0.1:7860
   ```

## Safe mock test (no model)
```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\.venv\Scripts\python.exe -m voice.tts_server --mock
```

## Notes
- Mandatory prefix (`Peacock, Meera here.`) is enforced by `voice/speech_validation.py` before TTS.
- Qwen3-TTS is TTS only; STT uses browser Web Speech API in the demo UI (text fallback available).
- Do not install Qwen/Torch into the Rasa `.venv`.
- FlashAttention2/SoX not required for this setup; warnings are expected.
