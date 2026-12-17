# Skills

This project uses Rasa agent skills to package reusable behavior. Each skill lives in `skills/<skill_name>/` and includes a `skill.md` definition (and optionally supporting code like `tools.py` or skill-scoped `responses.yml`).

## Available skills

### 1) `baggage_lookup`

- **Path:** `skills/baggage_lookup/`
- **Purpose:** Look up official Peacock Air hackathon booking fixtures for test passengers.
- **Files:**
  - `skill.md` — skill instructions and handling rules.
  - `tools.py` — `lookup_booking` tool with read-only synthetic fixture data.

**Supported booking fixtures (synthetic, not a live system):**
- `PCK482` — Priya Sharma (delayed bag in Dubai)
- `PCK517` — Arjun Nair (wants to cancel return; baggage support only)
- `PCK633` — Kavya Iyer (lost bag with reported valuable contents)
- `PCK709` — Rohan Mehta (insulin in missing bag; urgent welfare handling)

**Rules (from skill):**
- Use `lookup_booking` with the provided booking number.
- Treat tool results as read-only fixture data.
- If not found, say so plainly and ask the passenger to confirm the booking number.
- Never invent booking details, flag meanings, baggage location, delivery times, or compensation.
- Flag numbers are metadata from the challenge reference; their meanings are not defined.

### 2) `builtin_internal_error`

- **Path:** `skills/builtin_internal_error/`
- **Purpose:** Handles unrecoverable engine-turn errors (engine-activated, not routed by user intent).
- **Files:**
  - `skill.md` — ordered flow that selects a response based on `memory.system.error_reason`.
  - `responses.yml` — skill-scoped utterances for error cases.

**Handled error reasons:**
- `iteration_limit`
- `model_call_failed`
- `model_request_hook_failed`
- `tool_call_hook_failed`
- `could_not_finish`
- fallback: internal error

## Skill authoring notes

- Keep `skill.md` frontmatter clear (`name`, `description`).
- Put deterministic handling rules in the skill instructions.
- Keep responses consistent with the assistant persona.
- Every assistant response must begin with exactly: `Peacock, Meera here.`
- For data lookups, prefer explicit tool results over guessed information.
