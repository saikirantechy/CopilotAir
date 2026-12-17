# Contributing to CopilotAir

Thank you for improving Meera. Keep changes focused, testable, and consistent with the baggage-support safety rules.

## Development setup

```powershell
uv sync --locked
uv run python check.py setup
uv run python check.py
```

Create `.env` locally and never commit it. Qwen/PyTorch dependencies belong in the separate `..\.venv-qwen-tts` environment, not the Rasa environment.

## Before submitting changes

Run the offline checks:

```powershell
uv run python tests/test_meera_offline.py
uv run python tests/test_voice_validation.py
```

If conversation behavior changes, also run the relevant scenario evaluations and document the result. If voice behavior changes, verify `/health`, `/synthesize`, and the browser flow where practical.

## Required behavior

- Every assistant response starts with exactly `Peacock, Meera here.`
- Do not invent flag meanings, baggage tracking, arrival times, policies, or compensation.
- Do not add booking-modification behavior to the read-only baggage skill.
- Medication-related baggage cases must direct urgent needs to qualified medical assistance, never dosage instructions.
- Preserve the separation between Rasa conversation decisions and Qwen speech generation.

## Style

- Follow the existing Python and YAML structure.
- Prefer small, deterministic helpers and clear error handling.
- Keep secrets, virtual environments, model weights, caches, and unnecessary generated artifacts out of Git.
- Update relevant documentation when setup, configuration, architecture, or verified behavior changes.

## Pull requests

Describe the change, the safety impact, exact verification commands, and any manual checks still required. Include measured latency only when it was actually observed, along with device and model details.
