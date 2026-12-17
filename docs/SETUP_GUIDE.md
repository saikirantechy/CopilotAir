# Setup Guide (Windows)

## Prerequisites (observed)

- Windows 11
- PowerShell 5.1
- `uv` installed
- Node.js/npm installed (not required for Mantle text agent)
- Rasa Pro project venv at `rasa-first-agent\.venv` (Python 3.12.13, Rasa Pro 3.21.0.dev5)
- PostgreSQL 18 service `postgresql-x64-18` running on port 5433 (not required for this Mantle quickstart agent)

## Project path

Primary workspace: `C:\Dev\rasa-first-agent`  
Actual Rasa project: `C:\Dev\rasa-first-agent\rasa-first-agent`

## Install / sync

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
uv sync --locked
```

## Configure environment

`.env` must exist (already present in this workspace). Required keys:

- `RASA_LICENSE` (set)
- `GOOGLE_API_KEY` (set; used by current `integrations.yml` Gemini config)

Optional / not currently required by the active config:

- `ANTHROPIC_API_KEY` (empty)
- `DEEPGRAM_API_KEY` (empty; needed for voice step)

Do not commit `.env`.

## Offline validation

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\.venv\Scripts\python.exe check.py
.\.venv\Scripts\python.exe tests\test_meera_offline.py
```

## Train

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\.venv\Scripts\rasa.exe train
```

## Run Inspector (text)

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\.venv\Scripts\rasa.exe inspect --port 5005
```

Then open the local URL printed by Rasa Inspector.

## Voice (local demo, verified)

The working voice path is the local browser demo:

```powershell
cd C:\Dev\rasa-first-agent\rasa-first-agent
.\voice\start_voice_demo.ps1
```

Open `http://127.0.0.1:7860`. It uses browser Web Speech API for STT, Rasa REST on
port `5006`, and local Qwen3-TTS on port `8001`. No cloud speech key is needed.
Stop with `.\voice\stop_voice_demo.ps1`. Full evidence is in `docs/VOICE_SETUP.md`.

> Rasa Inspector already occupies port `5005`, and `rasa inspect` does not expose
> `/webhooks/rest/webhook`, so the voice demo uses `5006`.

## Voice (Azure Inspector, optional)

`voice.yml` / `integrations.yml` also configure Azure AI Speech for Inspector
browser mic/speaker, but `AZURE_SPEECH_API_KEY` is currently empty, so this path
is not active.

1. Create a free Azure Speech resource (Pricing tier **F0**) in Azure Portal.
2. Set in `.env`:
   - `AZURE_SPEECH_API_KEY=<your key>`
   - `AZURE_SPEECH_REGION=<your region>` (default `eastus`)
3. Voice config is already enabled in `integrations.yml`. To re-apply from `voice.yml`: `.\.venv\Scripts\python.exe voice.py enable`
4. Restart inspector: `.\.venv\Scripts\rasa.exe inspect --port 5005`

Disable Inspector voice:

```powershell
.\.venv\Scripts\python.exe voice.py disable
```
