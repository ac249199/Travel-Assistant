
from app.orchestration.response_guardrails import validate_response


# Test 1: Valid Agent A response
agent_a_response = {
    "status": "completed",
    "intent": "travel_information",
    "agent": "agent_a",
    "response": "Kashi Vishwanath Temple is in Varanasi."
}

# Test 2: Valid blocked response
blocked_response = {
    "status": "blocked",
    "intent": "travel_search",
    "agent": "guardrail",
    "response": "I can search hotels, flights and trains."
}

# Test 3: Invalid agent
invalid_agent_response = {
    "status": "completed",
    "intent": "travel_information",
    "agent": "unknown_agent",
    "response": "Test response"
}

# Test 4: Missing response content
missing_content_response = {
    "status": "completed",
    "intent": "travel_information",
    "agent": "agent_a"
}

# Test 5: Booking status without disclaimer
booking_response = {
    "status": "ready_for_booking",
    "intent": "booking",
    "agent": "agent_b",
    "response": "Your booking is confirmed."
}


results = [
    validate_response(agent_a_response),
    validate_response(blocked_response),
    validate_response(invalid_agent_response),
    validate_response(missing_content_response),
    validate_response(booking_response)
]


for index, result in enumerate(results, start=1):
    print(f"\nTest {index}:")
    print(result)


assert results[0]["status"] == "completed"
assert results[1]["status"] == "blocked"
assert results[2]["status"] == "error"
assert results[3]["status"] == "error"
assert "No reservation or payment has been made." in results[4]["response"]

print("\nAll response guardrail tests passed.")
