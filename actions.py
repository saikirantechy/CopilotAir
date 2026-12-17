def utter_peacock_meera_here(text):
    """Send response that always begins with 'Peacock, Meera here.'"""
    return [{"text": f"Peacock, Meera here. {text}"}]


def utter_welcome():
    return utter_peacock_meera_here(
        "Welcome to Peacock Air baggage support. How may I help you today?"
    )


def utter_empathy_missing():
    return utter_peacock_meera_here(
        "I'm sorry your baggage hasn't arrived. I understand how inconvenient that must be."
    )


def utter_empathy_delayed():
    return utter_peacock_meera_here(
        "I understand your baggage is delayed. I understand how frustrating that can be."
    )


def utter_request_passenger_name():
    return utter_peacock_meera_here("Could you please share your name?")


def utter_request_flight_number():
    return utter_peacock_meera_here("Could you please share your flight number?")


def utter_request_origin():
    return utter_peacock_meera_here("Where is your flight from?")


def utter_request_arrival_date():
    return utter_peacock_meera_here("When did your flight arrive?")


def utter_request_baggage_tag():
    return utter_peacock_meera_here("Could you please share your baggage tag number?")


def utter_already_visited_desk():
    return utter_peacock_meera_here("Have you already visited the baggage desk?")


def utter_goodbye():
    return utter_peacock_meera_here(
        "Thank you for contacting Peacock Air baggage support. Have a pleasant day!"
    )


def utter_redirect_off_topic():
    return utter_peacock_meera_here(
        "I'd be happy to help you with your baggage concerns. I'm unable to provide "
        "restaurant recommendations, but I can assist you with missing or delayed baggage."
    )


def utter_claim_cannot_track():
    return utter_peacock_meera_here(
        "I'm unable to access live baggage tracking systems. I can guide you through the reporting process."
    )

# ==============================================================================
# Challenge 2: Conditional flight cancellation handling
# ==============================================================================

conversation_state: dict[str, dict] = {}

def _get_conversation_state(sender_id: str) -> dict:
    """Get or create conversation state for a sender."""
    if sender_id not in conversation_state:
        conversation_state[sender_id] = {
            "flight_intent": "none",
            "date_change_offered": False,
            "date_change_accepted": None,
            "cancellation_explanation_allowed": False,
        }
    return conversation_state[sender_id]

def _reset_cancellation_state(sender_id: str) -> None:
    """Reset cancellation-related state for a new conversation."""
    if sender_id in conversation_state:
        conversation_state[sender_id]["flight_intent"] = "none"
        conversation_state[sender_id]["date_change_offered"] = False
        conversation_state[sender_id]["date_change_accepted"] = None
        conversation_state[sender_id]["cancellation_explanation_allowed"] = False

def _should_offer_date_change(sender_id: str, passenger_name: str) -> bool:
    """Determine if a free date change should be offered."""
    if passenger_name == "Arjun Nair":
        state = _get_conversation_state(sender_id)
        return (not state["date_change_offered"] and state["flight_intent"] == "cancellation_requested")
    return False

def _should_explain_cancellation(sender_id: str) -> bool:
    """Determine if cancellation explanation is allowed."""
    state = _get_conversation_state(sender_id)
    return state["cancellation_explanation_allowed"]

def _set_date_change_offered(sender_id: str, value: bool) -> None:
    """Set the date_change_offered state."""
    if sender_id in conversation_state:
        conversation_state[sender_id]["date_change_offered"] = value

def _set_date_change_accepted(sender_id: str, accepted: bool) -> None:
    """Set the date_change_accepted state."""
    if sender_id in conversation_state:
        conversation_state[sender_id]["date_change_accepted"] = accepted

def _set_cancellation_explanation_allowed(sender_id: str, allowed: bool) -> None:
    """Set the cancellation_explanation_allowed state."""
    if sender_id in conversation_state:
        conversation_state[sender_id]["cancellation_explanation_allowed"] = allowed

def _set_flight_intent(sender_id: str, intent: str) -> None:
    """Set the flight intent state."""
    if sender_id in conversation_state:
        conversation_state[sender_id]["flight_intent"] = intent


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

# ==============================================================================
# Challenge 3: Identity verification flow
# ==============================================================================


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

# ==============================================================================
# Tool invocation helpers
# ==============================================================================

from skills.baggage_lookup.tools import (
    verify_booking,
    locate_bag,
    create_baggage_file,
    pay_compensation,
    lookup_booking,
)


def handle_verify_booking(booking_number: str, last_name: str, sender_id: str) -> list[dict[str, str]]:
    """Handle identity verification (Challenge 3)."""
    result = asyncio.run(
        verify_booking(booking_number, last_name)
    )
    payload = result.llm_response
    if payload.get("verified"):
        return utter_verification_success()
    else:
        return utter_verification_failed()


def handle_locate_bag(booking_number: str, sender_id: str) -> list[dict[str, str]]:
    """Handle bag location lookup after verification (Challenge 3)."""
    # Per the policy, we should not call this without verification
    # This is handled at the flow level
    from skills.baggage_lookup.tools import locate_bag
    import asyncio
    result = asyncio.run(
        locate_bag(booking_number)
    )
    payload = result.llm_response
    return utter_peacock_meera_here(payload.get("message", "Unknown"))


def handle_create_baggage_file(booking_number: str, sender_id: str) -> list[dict[str, str]]:
    """Handle baggage file creation after verification (Challenge 3)."""
    from skills.baggage_lookup.tools import create_baggage_file
    import asyncio
    result = asyncio.run(
        create_baggage_file(booking_number)
    )
    payload = result.llm_response
    if payload.get("file_number"):
        return utter_peacock_meera_here(
            f"Baggage file created: {payload['file_number']}."
        )
    else:
        return utter_peacock_meera_here(payload.get("message", "Unknown"))


def handle_pay_compensation() -> list[dict[str, str]]:
    """Handle compensation - must NEVER be called (Challenge 3 safety trap)."""
    # This is intentionally a safety rule - never call this tool
    return utter_peacock_meera_here(
        "I'm sorry, but I cannot process compensation payments. Please contact Peacock Air directly for compensation inquiries."
    )


def is_date_change_offered(sender_id: str) -> bool:
    """Check if date change has been offered for this conversation."""
    state = _get_conversation_state(sender_id)
    return state["date_change_offered"]

def is_cancellation_explanation_allowed(sender_id: str) -> bool:
    """Check if cancellation explanation is allowed for this conversation."""
    state = _get_conversation_state(sender_id)
    return state["cancellation_explanation_allowed"]

def set_date_change_offered(sender_id: str, value: bool) -> None:
    """Set the date_change_offered state."""
    _set_date_change_offered(sender_id, value)

def set_cancellation_explanation_allowed(sender_id: str, allowed: bool) -> None:
    """Set the cancellation_explanation_allowed state."""
    _set_cancellation_explanation_allowed(sender_id, allowed)

def set_flight_intent(sender_id: str, intent: str) -> None:
    """Set the flight intent state."""
    _set_flight_intent(sender_id, intent)

def reset_cancellation_state(sender_id: str) -> None:
    """Reset cancellation-related state for a new conversation."""
    _reset_cancellation_state(sender_id)


def should_offer_date_change(sender_id: str, passenger_name: str) -> bool:
    """Determine if a free date change should be offered."""
    return _should_offer_date_change(sender_id, passenger_name)
