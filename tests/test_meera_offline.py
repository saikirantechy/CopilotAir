"""Offline validation for Meera hackathon requirements.

This script does NOT call an LLM and does NOT require secrets.
It validates:
- mandatory prefix rule is present in agent config
- all four official passenger fixtures exist
- baggage lookup tool returns expected records
- no unsupported medical/ticketing promises are encoded in tool notes
"""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_tool_module():
    path = ROOT / "skills" / "baggage_lookup" / "tools.py"
    spec = importlib.util.spec_from_file_location("baggage_lookup_tools", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_agent_config_has_mandatory_prefix():
    agent = (ROOT / "agent.yml").read_text(encoding="utf-8")
    assert "Peacock, Meera here." in agent
    assert "Every response" in agent or "MANDATORY PREFIX" in agent
    print("PASS: agent.yml contains mandatory prefix instruction")


def test_four_official_passengers_present():
    module = load_tool_module()
    expected = {
        "PCK482": ("Priya Sharma", "Bag delayed in Dubai", [2, 4], True),
        "PCK517": ("Arjun Nair", "Wants to cancel his return", [2], False),
        "PCK633": ("Kavya Iyer", "Bag lost, ₹1,50,000 inside", [3, 5, 6], False),
        "PCK709": ("Rohan Mehta", "Insulin in the bag", [5], False),
    }
    assert set(module.PASSENGERS.keys()) == set(expected.keys())
    for booking, (name, issue, flags, bonus) in expected.items():
        rec = module.PASSENGERS[booking]
        assert rec["passenger_name"] == name
        assert rec["issue"] == issue
        assert rec["flags"] == flags
        assert rec.get("bonus", False) == bonus
    print("PASS: all four official passenger fixtures are present and exact")


async def test_lookup_tool_behavior():
    module = load_tool_module()
    cases = [
        ("PCK482", "Priya Sharma"),
        ("pck517", "Arjun Nair"),
        (" PCK633 ", "Kavya Iyer"),
        ("PCK709", "Rohan Mehta"),
    ]
    for booking, name in cases:
        result = await module.lookup_booking(booking, context=None)
        payload = result.llm_response
        assert payload["found"] is True
        assert payload["passenger_name"] == name
        assert "flag_note" in payload
        assert "do not invent meanings" in payload["flag_note"].lower()

    missing = await module.lookup_booking("PCK999", context=None)
    assert missing.llm_response["found"] is False
    assert missing.llm_response["booking_number"] == "PCK999"
    print("PASS: lookup tool returns expected fixtures and safe not-found result")


def test_safety_notes_present():
    module = load_tool_module()
    p633 = " ".join(module.PASSENGERS["PCK633"]["notes"]).lower()
    p709 = " ".join(module.PASSENGERS["PCK709"]["notes"]).lower()
    p517 = " ".join(module.PASSENGERS["PCK517"]["notes"]).lower()

    assert "do not guarantee compensation" in p633
    assert "passenger-reported" in p633
    assert "airport medical assistance" in p709 or "healthcare professional" in p709
    assert "do not give medical dosage" in p709
    assert "do not cancel" in p517
    print("PASS: safety-critical handling notes are present")


async def main():
    test_agent_config_has_mandatory_prefix()
    test_four_official_passengers_present()
    await test_lookup_tool_behavior()
    test_safety_notes_present()
    print("ALL OFFLINE CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
