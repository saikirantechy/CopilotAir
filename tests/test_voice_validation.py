"""Offline tests for Meera voice prefix validation (no model/API required)."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from voice.speech_validation import REQUIRED_PREFIX, validate_meera_response


def test_empty():
    assert validate_meera_response("") == REQUIRED_PREFIX
    assert validate_meera_response(None) == REQUIRED_PREFIX
    print("PASS: empty input")


def test_already_prefixed():
    msg = "Peacock, Meera here. How can I help you with your baggage?"
    assert validate_meera_response(msg) == msg
    print("PASS: already prefixed")


def test_missing_prefix():
    msg = "I am sorry your bag is delayed."
    out = validate_meera_response(msg)
    assert out.startswith(REQUIRED_PREFIX)
    assert "I am sorry your bag is delayed." in out
    print("PASS: missing prefix")


def test_near_miss_prefix():
    msg = "Peacock Meera here I can help with that."
    out = validate_meera_response(msg)
    assert out.startswith(REQUIRED_PREFIX)
    assert out.count("Peacock, Meera here.") == 1
    print("PASS: near-miss prefix normalized")


def test_duplicate_prefix_removed():
    msg = "Hello Peacock, Meera here. Please share your booking number."
    out = validate_meera_response(msg)
    assert out.startswith(REQUIRED_PREFIX)
    assert out.lower().count("peacock") == 1
    print("PASS: duplicate prefix")


def main():
    test_empty()
    test_already_prefixed()
    test_missing_prefix()
    test_near_miss_prefix()
    test_duplicate_prefix_removed()
    print("ALL VOICE VALIDATION TESTS PASSED")


if __name__ == "__main__":
    main()
