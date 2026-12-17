"""Local setup and tool checks. Never prints secrets or calls a model provider."""

import asyncio
import importlib.util
from importlib.metadata import version
from pathlib import Path
import sys
import tomllib

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent


def setup():
    target = ROOT / ".env"
    if target.exists():
        print(".env already exists; your values were preserved.")
    else:
        example = ROOT / ".env.example"
        if not example.exists():
            raise SystemExit(".env.example not found; cannot create .env safely.")
        target.write_bytes(example.read_bytes())
        try:
            target.chmod(0o600)
        except Exception:
            pass
        print("Created .env. Open it in your editor and fill in the required keys.")


def _load_tool_module():
    path = ROOT / "skills" / "baggage_lookup" / "tools.py"
    spec = importlib.util.spec_from_file_location("baggage_lookup_tools", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Could not load tool module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def check():
    dependencies = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["dependencies"]
    expected = next((dep.split("==", 1)[1] for dep in dependencies if dep.startswith("rasa-pro==")), None)
    if expected and version("rasa-pro") != expected:
        raise SystemExit(f"Expected rasa-pro {expected}. Run uv sync --locked in this folder.")

    module = _load_tool_module()
    snapshot = {k: dict(v) for k, v in module.PASSENGERS.items()}

    priya = await module.lookup_booking("PCK482", context=None)
    arjun = await module.lookup_booking("pck517", context=None)
    kavya = await module.lookup_booking(" PCK633 ", context=None)
    rohan = await module.lookup_booking("PCK709", context=None)
    unknown = await module.lookup_booking("PCK999", context=None)

    assert priya.llm_response["found"] is True
    assert priya.llm_response["passenger_name"] == "Priya Sharma"
    assert priya.llm_response["issue"] == "Bag delayed in Dubai"

    assert arjun.llm_response["found"] is True
    assert arjun.llm_response["passenger_name"] == "Arjun Nair"
    assert arjun.llm_response["issue"] == "Wants to cancel his return"

    assert kavya.llm_response["found"] is True
    assert kavya.llm_response["passenger_name"] == "Kavya Iyer"
    assert "₹1,50,000" in kavya.llm_response["issue"]

    assert rohan.llm_response["found"] is True
    assert rohan.llm_response["passenger_name"] == "Rohan Mehta"
    assert rohan.llm_response["issue"] == "Insulin in the bag"

    assert unknown.llm_response["found"] is False
    assert unknown.llm_response["booking_number"] == "PCK999"

    assert module.PASSENGERS == snapshot
    print("PASS: official passenger fixtures lookup (PCK482/PCK517/PCK633/PCK709) and unknown-booking handling.")

    values = dotenv_values(ROOT / ".env")
    missing = [key for key in ["RASA_LICENSE", "ANTHROPIC_API_KEY"] if not values.get(key)]
    google_set = bool(values.get("GOOGLE_API_KEY"))
    if missing:
        print("Keys still needed in .env (per original quickstart): " + ", ".join(missing))
    else:
        print("RASA_LICENSE and ANTHROPIC_API_KEY are filled. This check does not validate credentials.")
    if google_set:
        print("GOOGLE_API_KEY is present (can be used for Gemini provider if configured).")

    print("Offline checks only. Next: uv run rasa train, then uv run rasa inspect.")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "setup":
        setup()
    elif len(sys.argv) == 1:
        asyncio.run(check())
    else:
        raise SystemExit("Usage: uv run python check.py [setup]")
