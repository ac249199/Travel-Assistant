
from app.orchestration.response_guardrails import validate_response
from app.orchestration.intent_classifier import classify_intent
from app.orchestration.followup_resolver import resolve_followup

from app.agents.booking_workflow import booking_states
from app.agents.agent_a import run_agent_a

from app.agents.agent_b import (
    run_agent_b,
    conversation_states
)

from app.agents.travel_search import travel_search_states

from app.orchestration.input_guardrails import (
    validate_user_input,
    validate_travel_search_scope
)


# =====================================================
# FINAL RESPONSE VALIDATOR
# =====================================================

def finalize_response(result: dict) -> dict:
    return validate_response(result)


# =====================================================
# MAIN ORCHESTRATOR
# =====================================================

async def orchestrate(
    user_query: str,
    conversation_id: str = "default",
    conversation_history: list = None
):

    print("\n========== ORCHESTRATOR ==========")

    # =====================================================
    # STEP 0: INPUT GUARDRAIL
    # =====================================================

    input_check = validate_user_input(user_query)

    if not input_check.allowed:
        return finalize_response({
            "status": "blocked",
            "intent": "invalid_input",
            "agent": "guardrail",
            "response": input_check.message
        })

    # =====================================================
    # STEP 1: CHECK PENDING AGENT B STATES
    # =====================================================

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): A pending
#   workflow still captures every message (now explicitly, without classification). No cancel or
#   topic-switch handling yet.
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): The new code
#   still passes response.get('status') through, so 'awaiting_station_selection' / 'error' still hit
#   the guardrail fallback.
<<<<<<< HEAD
    # Continue an existing Booking conversation
    # REVIEW (Arko Sengupta): Sticky state: once a conversation is in a workflow, EVERY message goes
    #   there - even 'tell me about Ganga Aarti'. There is no cancel/escape or topic-change detection.
    #   These module-level dicts are lost on restart, never cleaned up (memory leak), not shared
    #   across workers, and hold customer PII. Consider a LangGraph StateGraph with a checkpointer.
    if conversation_id in booking_states:

        print("Continuing existing Booking conversation...")

        response = await run_agent_b(
            user_query=user_query,
            conversation_id=conversation_id
        )

        current_booking = booking_states.get(conversation_id)

        if current_booking is None:
            status = "completed"

        elif current_booking["booking_status"] == "ready_for_booking":
            status = "ready_for_booking"

        else:
            status = "awaiting_information"

        return finalize_response({
            "status": status,
            "intent": "booking",
            "agent": "agent_b",
            "response": response
        })

    # Continue an existing Trip Planning conversation
    if conversation_id in conversation_states:

        print("Continuing existing Trip Planning conversation...")

        response = await run_agent_b(
            user_query=user_query,
            conversation_id=conversation_id
        )

        status = (
            "awaiting_information"
            if conversation_id in conversation_states
            else "completed"
        )

        return finalize_response({
            "status": status,
            "intent": "trip_planning",
            "agent": "agent_b",
            "response": response
        })

    # Continue an existing Travel Search conversation
    if conversation_id in travel_search_states:

        print("Continuing existing Travel Search conversation...")

        response = await run_agent_b(
            user_query=user_query,
            conversation_id=conversation_id
        )

        if isinstance(response, dict):

            # REVIEW (Arko Sengupta): Statuses like 'awaiting_station_selection' and 'error' are
            #   passed through here but are NOT in VALID_STATUSES (response_guardrails.py), so the
            #   response is replaced by the generic fallback. Result: the train station selection list
            #   is never shown to the user.
            status = response.get(
                "status",
                "completed"
            )

        else:

            status = (
                "awaiting_information"
                if conversation_id in travel_search_states
                else "completed"
            )

        return finalize_response({
            "status": status,
            "intent": "travel_search",
            "agent": "agent_b",
            "response": response
        })
=======
    has_pending_agent_b_state = (
        conversation_id in booking_states
        or conversation_id in conversation_states
        or conversation_id in travel_search_states
    )

    print(
        "Pending Agent B State:",
        has_pending_agent_b_state
    )
>>>>>>> adee059 (Update travel assistant orchestration and agents)

    # =====================================================
    # STEP 2: RESOLVE QUERY AND IDENTIFY INTENT
    # =====================================================

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): classify_intent
#   is still a blocking sync call, and followup_resolver adds one more serial LLM call.
<<<<<<< HEAD
    # REVIEW (Arko Sengupta): Blocking sync call inside an async function. This is also the 1st of 3
    #   serial LLM calls (classifier -> Agent B router -> extractor) before any real work; the router
    #   repeats this same decision.
    classification = classify_intent(user_query)
=======
    if has_pending_agent_b_state:
>>>>>>> adee059 (Update travel assistant orchestration and agents)

        # Preserve the exact user reply.
        # Agent B needs the original value to update
        # the existing conversation state.

        resolved_query = user_query

        # Continue the existing Agent B workflow
        # without classifying the reply as a new request.

        target_agent = "agent_b"

        if conversation_id in booking_states:
            intent = "booking"

        elif conversation_id in conversation_states:
            intent = "trip_planning"

        elif conversation_id in travel_search_states:
            intent = "travel_search"

        print("Continuing pending Agent B workflow.")

    else:

        # Resolve contextual follow-ups only when
        # there is no active Agent B workflow.

        resolved_query = resolve_followup(
            user_query=user_query,
            conversation_history=conversation_history or []
        )

        # Classify new requests normally.

        classification = classify_intent(resolved_query)

        intent = classification.intent
        target_agent = classification.target_agent

    print("Original Query:", user_query)
    print("Resolved Query:", resolved_query)
    print("Detected Intent:", intent)
    print("Target Agent:", target_agent)

    # =====================================================
    # STEP 3: TRAVEL SEARCH SCOPE GUARDRAIL
    # =====================================================

    # Existing workflows have already passed their
    # initial scope validation. Preserve their follow-ups.

    if (
        target_agent == "agent_b"
        and intent in ["travel_search", "booking"]
        and not has_pending_agent_b_state
    ):

        scope_check = validate_travel_search_scope(
            resolved_query
        )

        if not scope_check.allowed:
            return finalize_response({
                "status": "blocked",
                "intent": intent,
                "agent": "guardrail",
                "response": scope_check.message
            })

    # =====================================================
    # STEP 4: ROUTE TO AGENT B
    # =====================================================

    if target_agent == "agent_b":

        if conversation_id in booking_states:
            print("Continuing existing Booking conversation...")

        elif conversation_id in conversation_states:
            print("Continuing existing Trip Planning conversation...")

        elif conversation_id in travel_search_states:
            print("Continuing existing Travel Search conversation...")

        else:
            print("Starting a new Agent B workflow...")

        response = await run_agent_b(
            user_query=resolved_query,
            conversation_id=conversation_id
        )

        # =================================================
        # DETERMINE RESPONSE STATUS
        # =================================================

        if conversation_id in booking_states:

            current_booking = booking_states[conversation_id]

            if current_booking["booking_status"] == "ready_for_booking":
                status = "ready_for_booking"

            else:
                status = "awaiting_information"

        elif isinstance(response, dict):

            status = response.get("status", "completed")

        elif conversation_id in conversation_states:

            status = "awaiting_information"

        elif conversation_id in travel_search_states:

            status = "awaiting_information"

        else:

            status = "completed"

        return finalize_response({
            "status": status,
            "intent": intent,
            "agent": "agent_b",
            "response": response
        })

    # =====================================================
    # STEP 5: HANDLE CLARIFICATION
    # =====================================================

    if classification.clarification_needed:

        return finalize_response({
            "status": "clarification_required",
            "intent": intent,
            "agent": target_agent,
            "missing_information": classification.missing_information
        })

    # =====================================================
    # STEP 6: ROUTE TO AGENT A
    # =====================================================

    if target_agent == "agent_a":

        print("Forwarding request to Agent A...")

        response = await run_agent_a(
            user_query=resolved_query,
            conversation_history=conversation_history or []
        )

        return finalize_response({
            "status": "completed",
            "intent": intent,
            "agent": "agent_a",
            "response": response
        })

    # =====================================================
    # STEP 7: GENERAL CONVERSATION
    # =====================================================

    return finalize_response({
        "status": "general",
        "intent": "general",
        "agent": "general",
        # REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): 'This is
        #   a general conversation.' placeholder is still returned.
        # REVIEW (Arko Sengupta): Placeholder text is shown to users for greetings like 'Hello'. Add a
        #   real general-chat response.
        "message": "This is a general conversation."
    })
