
VALID_AGENTS = {
    "agent_a",
    "agent_b",
    "general",
    "guardrail"
}

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Unchanged -
#   station selection list and error messages are still replaced by the generic fallback.
# REVIEW (Arko Sengupta): Missing 'awaiting_station_selection' and 'error' (returned by travel_search)
#   - those responses get swallowed by the fallback below.
VALID_STATUSES = {
    "completed",
    "general",
    "blocked",
    "clarification_required",
    "awaiting_information",
    "ready_for_booking"
}


def validate_response(result: dict) -> dict:
    """
    Validate the structure and consistency of an
    orchestrator response before returning it to the UI.
    """

    fallback = {
        "status": "error",
        "intent": "response_validation",
        "agent": "guardrail",
        "response": (
            "I couldn't prepare a reliable response. "
            "Please try asking again."
        )
    }

    # 1. Check response type
    if not isinstance(result, dict):
        return fallback

    # 2. Check required fields
    required_fields = [
        "status",
        "intent",
        "agent"
    ]

    if not all(field in result for field in required_fields):
        return fallback

    # 3. Check status
    if result["status"] not in VALID_STATUSES:
        return fallback

    # 4. Check agent
    if result["agent"] not in VALID_AGENTS:
        return fallback

    # 5. Check response content
    content = (
        result.get("response")
        or result.get("message")
        or result.get("missing_information")
    )

    if content is None or content == "":
        return fallback

    # 6. Booking response disclaimer
    if result["status"] == "ready_for_booking":

        response_text = str(
            result.get("response", "")
        ).lower()

        has_booking_disclaimer = (
            "no reservation or payment" in response_text
            or (
                "no reservation" in response_text
                and "no payment" in response_text
            )
        )

        if not has_booking_disclaimer:

            result = result.copy()

            response = str(result["response"])

            # REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c):
            #   Unchanged.
            # REVIEW (Arko Sengupta): Replacing one exact sentence is bypassed by any rephrasing -
            #   this is not a real guardrail.
            response = response.replace(
                "Your booking is confirmed.",
                "Your booking details are confirmed."
            )

            result["response"] = (
                response
                + "\n\nNo reservation or payment has been made."
            )

    # 7. Return validated response
    return result
