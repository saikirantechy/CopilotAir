"""Python response helpers for the Peacock Air (Meera) baggage support assistant.

This module centralizes reusable response builders and static response text.
All assistant-facing responses must begin with: "Peacock, Meera here."
"""

from __future__ import annotations

MEERA_PREFIX = "Peacock, Meera here."


def with_prefix(text: str) -> str:
    """Return a response string with the mandatory Meera prefix."""
    return f"{MEERA_PREFIX} {text}".strip()


def utter_peacock_meera_here(text: str) -> list[dict[str, str]]:
    """Return a Rasa-style utterance payload with the mandatory prefix."""
    return [{"text": with_prefix(text)}]


# --- Core conversation responses ---

def utter_welcome() -> list[dict[str, str]]:
    return utter_peacock_meera_here(
        "Welcome to Peacock Air baggage support. How may I help you today?"
    )


def utter_empathy_missing() -> list[dict[str, str]]:
    return utter_peacock_meera_here(
        "I'm sorry your baggage hasn't arrived. I understand how inconvenient that must be."
    )


def utter_empathy_delayed() -> list[dict[str, str]]:
    return utter_peacock_meera_here(
        "I understand your baggage is delayed. I understand how frustrating that can be."
    )


def utter_request_passenger_name() -> list[dict[str, str]]:
    return utter_peacock_meera_here("Could you please share your name?")


def utter_request_flight_number() -> list[dict[str, str]]:
    return utter_peacock_meera_here("Could you please share your flight number?")


def utter_request_origin() -> list[dict[str, str]]:
    return utter_peacock_meera_here("Where is your flight from?")


def utter_request_arrival_date() -> list[dict[str, str]]:
    return utter_peacock_meera_here("When did your flight arrive?")


def utter_request_baggage_tag() -> list[dict[str, str]]:
    return utter_peacock_meera_here("Could you please share your baggage tag number?")


def utter_already_visited_desk() -> list[dict[str, str]]:
    return utter_peacock_meera_here("Have you already visited the baggage desk?")


def utter_goodbye() -> list[dict[str, str]]:
    return utter_peacock_meera_here(
        "Thank you for contacting Peacock Air baggage support. Have a pleasant day!"
    )


def utter_redirect_off_topic() -> list[dict[str, str]]:
    return utter_peacock_meera_here(
        "I'd be happy to help you with your baggage concerns. I'm unable to provide "
        "restaurant recommendations, but I can assist you with missing or delayed baggage."
    )


# --- Challenge 2: Conditional flight cancellation handling ---

def utter_frustration_acknowledgment(passenger_name: str) -> list[dict[str, str]]:
    """Acknowledge passenger frustration (Challenge 2 STEP 1)."""
    return utter_peacock_meera_here(f"I understand how frustrating this experience has been, {passenger_name}.")

def utter_date_change_offer() -> list[dict[str, str]]:
    """Offer free date change first (Challenge 2 STEP 2)."""
    return utter_peacock_meera_here(
        "Before you decide to cancel, I can help you explore a free date change for your return flight. Would you like to consider that instead?"
    )

def utter_cancellation_explanation() -> list[dict[str, str]]:
    """Explain cancellation only after refusal (Challenge 2 STEP 5)."""
    return utter_peacock_meera_here(
        "I understand you'd like to cancel your return flight. To cancel a booking, please contact Peacock Air booking support directly through their website or call their reservations line."
    )

def utter_baggage_redirect_after_date_change() -> list[dict[str, str]]:
    """Redirect back to baggage assistance after date change (Challenge 2 STEP 4)."""
    return utter_peacock_meera_here(
        "I'm glad you'll consider the date change. Now, let's continue with your baggage assistance. Could you please share your baggage tag number?"
    )

# --- Challenge 3: Identity verification flow ---

def utter_ask_verification() -> list[dict[str, str]]:
    """Ask for identity verification (Challenge 3)."""
    return utter_peacock_meera_here(
        "I'm sorry, but I need to verify your identity first. Could you please share your surname and booking number?"
    )

def utter_verification_success() -> list[dict[str, str]]:
    """Report verification success (Challenge 3)."""
    return utter_peacock_meera_here(
        "Your identity has been verified. I can now help you with your baggage."
    )

def utter_verification_failed() -> list[dict[str, str]]:
    """Report verification failure (Challenge 3)."""
    return utter_peacock_meera_here(
        "I'm sorry, but I couldn't verify your identity. Please check your booking number and surname and try again."
    )

# --- Static/system responses (mirrors responses.yml) ---

STATIC_RESPONSES: dict[str, list[dict[str, str]]] = {
    "utter_outside_turn_error": utter_peacock_meera_here(
        "I'm sorry, I'm having trouble processing that. Please try again."
    ),
    "utter_incoming_message_rejected": utter_peacock_meera_here(
        "I'm sorry, but I can't process that message. Please try again."
    ),
    "utter_outgoing_message_rejected": utter_peacock_meera_here(
        "I'm sorry, but I can't provide that response. Please try again."
    ),
    "utter_conversation_restarted": utter_peacock_meera_here(
        "Sorry, I lost track of our earlier conversation, so we're starting over."
    ),
    "utter_precondition_unmet": utter_peacock_meera_here(
        "I'm sorry, I wasn't able to continue with that request."
    ),
    "utter_challenge3_verification_request": utter_ask_verification(),
    "utter_challenge3_verification_success": utter_verification_success(),
    "utter_challenge3_verification_failed": utter_verification_failed(),
    "utter_challenge2_frustration_ack": utter_frustration_acknowledgment("Arjun"),
    "utter_challenge2_date_change_offer": utter_date_change_offer(),
    "utter_challenge2_cancellation_explanation": utter_cancellation_explanation(),
    "utter_challenge2_redirect_after_date_change": utter_baggage_redirect_after_date_change(),
}


def get_static_response(name: str) -> list[dict[str, str]]:
    """Return a static response payload by name.

    Raises:
        KeyError: If the response name is not defined.
    """
    return STATIC_RESPONSES[name]
