
from dataclasses import dataclass


MAX_QUERY_LENGTH = 2000


@dataclass
class GuardrailResult:
    allowed: bool
    message: str = ""
    reason: str = ""


def validate_user_input(user_query: str) -> GuardrailResult:
    """
    Basic validation before processing a user message.
    """

    if not isinstance(user_query, str):
        return GuardrailResult(
            allowed=False,
            reason="invalid_input_type",
            message="Please enter your request as text."
        )

    query = user_query.strip()

    if not query:
        return GuardrailResult(
            allowed=False,
            reason="empty_input",
            message="Please enter a message so I can help you."
        )

    if len(query) > MAX_QUERY_LENGTH:
        return GuardrailResult(
            allowed=False,
            reason="input_too_long",
            message=(
                f"Your message is too long. "
                f"Please keep it under {MAX_QUERY_LENGTH} characters."
            )
        )

    return GuardrailResult(allowed=True)


def validate_travel_search_scope(user_query: str) -> GuardrailResult:
    """
    Restrict Agent B travel searches to hotels, flights and trains.
    """

    query = user_query.lower()

    search_indicators = [
        "search",
        "find",
        "show me",
        "look for",
        "book",
        "reserve",
        "availability",
        "tickets"
    ]

    # REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Unchanged -
    #   'find business class flights' is still blocked.
    # REVIEW (Arko Sengupta): Substring matching bug: 'bus' matches 'business', so 'find business
    #   class flights' is BLOCKED; 'cab' matches 'vocabulary'. Use word boundaries (\b) or let the
    #   classifier own scope. There are also no prompt-injection checks.
    unsupported_services = [
        "bus",
        "buses",
        "restaurant",
        "restaurants",
        "sightseeing",
        "local transport",
        "taxi",
        "cab",
        "activities",
        "activity"
    ]

    is_search_request = any(
        indicator in query for indicator in search_indicators
    )

    is_unsupported_service = any(
        service in query for service in unsupported_services
    )

    if is_search_request and is_unsupported_service:
        return GuardrailResult(
            allowed=False,
            reason="unsupported_travel_search",
            message=(
                "I can currently search for hotels, flights and trains. "
                "I cannot directly search or book buses, restaurants, "
                "sightseeing activities or local transport."
            )
        )

    return GuardrailResult(allowed=True)
