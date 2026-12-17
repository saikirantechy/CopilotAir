"""Reliability hooks for Meera.

Gemini 3.x reasoning models can spend the default output budget on internal
reasoning and return no visible text. Give the completion enough room, and if a
completion is still empty after the engine's retries, emit a safe prefixed
fallback instead of failing the whole turn.
"""

from __future__ import annotations

import re

import structlog

from rasa.mantle.hooks import (
    ModelRequestPayload,
    ModelResponsePayload,
    OutgoingTextPayload,
    modify_model_request,
    modify_model_response,
    modify_outgoing_text,
)

structlogger = structlog.get_logger()

REQUIRED_PREFIX = "Peacock, Meera here."
EMPTY_RESPONSE_FALLBACK = (
    "Peacock, Meera here. I'm sorry, I'm having trouble processing that. "
    "Please try again."
)


def _normalize_one(text: str) -> str:
    raw = text.strip()
    if not raw:
        return ""

    if raw.lower().startswith(REQUIRED_PREFIX.lower()):
        rest = raw[len(REQUIRED_PREFIX):].lstrip(" -:,\t")
        return REQUIRED_PREFIX if not rest else f"{REQUIRED_PREFIX} {rest}"

    near_miss = re.match(
        r"^\s*peacock\s*,?\s*meera\s*here\s*[.!:,]?\s*",
        raw,
        flags=re.IGNORECASE,
    )
    if near_miss:
        rest = raw[near_miss.end():].lstrip(" -:,\t")
        return REQUIRED_PREFIX if not rest else f"{REQUIRED_PREFIX} {rest}"

    duplicate = raw.lower().find(REQUIRED_PREFIX.lower())
    if duplicate > 0:
        rest = raw[duplicate + len(REQUIRED_PREFIX):].lstrip(" -:,\t")
        return REQUIRED_PREFIX if not rest else f"{REQUIRED_PREFIX} {rest}"

    return f"{REQUIRED_PREFIX} {raw}"


def _with_required_prefix(text: str | None) -> str:
    """Prefix every line, because Mantle may split one completion into messages."""
    raw = str(text or "").strip()
    if not raw:
        return REQUIRED_PREFIX
    if "\n" not in raw:
        return _normalize_one(raw)
    return "\n".join(_normalize_one(line) for line in raw.splitlines() if line.strip())


@modify_outgoing_text()
async def enforce_meera_prefix(payload: OutgoingTextPayload) -> OutgoingTextPayload:
    """Guarantee the prefix on every delivered bot message, on every channel."""
    normalized = _with_required_prefix(payload.text)
    if normalized == (payload.text or ""):
        return payload
    return payload.model_copy(update={"text": normalized})


@modify_model_request()
async def allow_gemini_reasoning(request: ModelRequestPayload) -> ModelRequestPayload:
    """Leave enough output tokens for reasoning plus the visible reply."""
    settings = dict(request.model_settings or {})
    settings["max_tokens"] = 2048
    return request.model_copy(
        update={
            "messages": request.messages,
            "model_settings": settings,
        }
    )


@modify_model_response()
async def safe_model_response(response: ModelResponsePayload) -> ModelResponsePayload:
    """Guarantee a prefixed, non-empty text on every visible completion."""
    has_text = bool(response.text and response.text.strip())
    has_tools = bool(response.tool_calls)

    if has_text:
        normalized = _with_required_prefix(response.text)
        if normalized == response.text:
            return response
        return response.model_copy(update={"text": normalized})

    # A tool-only completion is valid and must not produce user-facing text.
    if has_tools:
        return response

    structlogger.warning(
        "meera.hooks.empty_llm_response_filled",
        sender_id=response.sender_id,
    )
    return response.model_copy(
        update={
            "text": EMPTY_RESPONSE_FALLBACK,
            "tool_calls": [],
        }
    )
