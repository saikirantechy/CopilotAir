"""Deterministic response validator for Meera.

Ensures every response (text and speech) begins with the exact mandatory prefix.
"""

from __future__ import annotations

REQUIRED_PREFIX = "Peacock, Meera here."


def _normalize_whitespace(text: str) -> str:
    return " ".join(text.strip().split())


def validate_meera_response(text: str | None) -> str:
    """Return a response that starts with the exact mandatory prefix.

    Rules:
    - Empty/None responses become the prefix only.
    - If the prefix is already present at the start (case-insensitive, allowing
      minor whitespace variation), normalize it to the exact prefix.
    - If the response contains the prefix later, remove the duplicate and keep
      the remaining meaning.
    - Otherwise prepend the exact prefix.
    """
    if text is None:
        return REQUIRED_PREFIX

    raw = str(text).strip()
    if not raw:
        return REQUIRED_PREFIX

    # Normalize common prefix variants (missing comma/period/spacing/case).
    prefix_lower = REQUIRED_PREFIX.lower()
    raw_lower = raw.lower()

    if raw_lower.startswith(prefix_lower):
        rest = raw[len(REQUIRED_PREFIX):].lstrip(" -:,\n\t")
        return REQUIRED_PREFIX if not rest else f"{REQUIRED_PREFIX} {rest}"

    # Handle near-miss variants like "Peacock Meera here" / extra spaces.
    compact_prefix = "peacock meera here"
    compact_raw = " ".join(raw_lower.split())
    if compact_raw.startswith(compact_prefix):
        # Remove the comparable leading chars from the original by walking words.
        # Simpler: strip a forgiving prefix via regex-like manual parse.
        import re

        m = re.match(r"^\s*peacock\s*,?\s*meera\s*here\s*[.!:,]?\s*", raw, flags=re.IGNORECASE)
        if m:
            rest = raw[m.end():].strip()
            return REQUIRED_PREFIX if not rest else f"{REQUIRED_PREFIX} {rest}"

    # Remove accidental duplicate prefix later in text.
    import re

    dup = re.compile(r"\s*peacock\s*,?\s*meera\s*here\s*[.!:,]?\s*", flags=re.IGNORECASE)
    cleaned = dup.sub(" ", raw).strip()
    cleaned = " ".join(cleaned.split())
    if not cleaned:
        return REQUIRED_PREFIX
    return f"{REQUIRED_PREFIX} {cleaned}"
