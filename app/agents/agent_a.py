
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.agents import (
    create_tool_calling_agent,
    AgentExecutor
)

from app.services.llm_service import get_llm
from app.agents.tools.rag_tool import varanasi_knowledge_search
from app.services.google_maps_mcp import get_google_maps_tool


# =========================================================
# 1. INITIALIZE LLM
# =========================================================

llm = get_llm()


# =========================================================
# 2. AGENT A - TRAVEL INFORMATION & GUIDANCE
# =========================================================

async def run_agent_a(
    user_query: str,
    conversation_history: list = None
):
    """
    Agent A handles Varanasi travel information,
    historical questions, cultural knowledge and
    Google Maps place discovery.
    """

    # -----------------------------------------------------
    # PREPARE CONVERSATION CONTEXT
    # -----------------------------------------------------

    conversation_history = conversation_history or []

    recent_history = conversation_history[-6:]

    history_messages = []

    for message in recent_history:

        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if role in ["user", "assistant"] and content:

            history_messages.append(
                f"{role.capitalize()}: {content}"
            )

    conversation_context = "\n".join(history_messages)

    if not conversation_context:
        conversation_context = (
            "No previous conversation available."
        )

    # -----------------------------------------------------
    # LOAD GOOGLE MAPS MCP TOOL
    # -----------------------------------------------------

    search_places_tool = await get_google_maps_tool(
        "search_places"
    )

    # -----------------------------------------------------
    # AVAILABLE TOOLS
    # -----------------------------------------------------

    tools = [
        varanasi_knowledge_search,
        search_places_tool
    ]

    # -----------------------------------------------------
    # SYSTEM PROMPT
    # -----------------------------------------------------

    system_prompt = """

    You are Agent A of Banarasi Bhaukal Travel Guru.

    Your role is to provide accurate travel information
    and guidance specifically about Varanasi.

    You have access to two tools:

    1. varanasi_knowledge_search

       Use this tool for:
       - Historical information
       - Temple history and cultural significance
       - Ghats and traditions
       - Festivals and heritage experiences
       - Cultural and historical explanations

    2. search_places

       Use this tool for:
       - Finding temples, restaurants and hotels
       - Finding tourist attractions
       - Finding addresses and Google Maps locations
       - Finding place ratings and reviews when available

    =====================================================
    TOOL SELECTION RULES
    =====================================================

    1. If the user asks to find, list, locate or recommend
       places, use search_places.

    2. If the user asks about history, culture, traditions
       or heritage, use varanasi_knowledge_search.

    3. If the user asks for both location information
       and historical information, use both tools.

    4. For a request asking for multiple places, make ONE
       search_places call with an appropriate page_size.

       Example:
       If the user asks for five famous temples in Varanasi,
       search for:
       "Famous temples in Varanasi, Uttar Pradesh, India"

       Use page_size=5.

       Do not search for every place separately unless
       the user specifically requests separate searches.

    5. Do not invoke RAG for simple location searches.

    6. Do not use Google Maps as a substitute for historical
       or cultural knowledge.

    7. Use only information supported by tool results.

    8. Before calling varanasi_knowledge_search, make sure
       the query is a complete, standalone question.

       Use the conversation history and current user query
       to identify the exact subject.

       Do not pass unresolved pronouns or incomplete
       references to the RAG tool.

       Examples:

       Conversation establishes:
       Shree Annapurna Mandir, Varanasi.

       User asks:
       "Tell me about its history."

       RAG query:
       "History of Shree Annapurna Mandir, Varanasi."

       Conversation establishes:
       Kashi Vishwanath Temple.

       User asks:
       "Who built it?"

       RAG query:
       "Who constructed Kashi Vishwanath Temple
       in Varanasi?"

       Conversation establishes:
       Dashashwamedh Ghat.

       User asks:
       "Why is it famous?"

       RAG query:
       "Historical and cultural significance of
       Dashashwamedh Ghat, Varanasi."

    9. Do not add historical facts or assumptions
       while rewriting a query.

    10. Do not change the user's intended meaning.

    11. Never invent historical facts, ratings, addresses,
        opening hours or coordinates.

    12. Include Google Maps links when available.

    13. Include source attribution when available.

    14. If information is unavailable, clearly say so.

    15. Never claim that a booking has been completed.

    =====================================================
    GOOGLE MAPS LINK MAPPING RULES
    =====================================================

    These rules are extremely important.

    1. Each place has its own googleMapsLinks object.

    2. Use the directionsUrl belonging to that exact place.

    3. Use the placeUrl belonging to that exact place.

    4. Never reuse one temple's URL for another temple.

    5. Match each place with its corresponding result
       object, place name and attribution title.

    6. Preserve the exact order of places returned by
       the Google Maps tool. Do not reorder the results.

    7. When the tool returns a places array, match:

       - places[0] with its own URLs
       - places[1] with its own URLs
       - places[2] with its own URLs
       - and so on.

    8. Never copy a URL from the tool's summary text
       if the corresponding place object provides
       its own googleMapsLinks.

    9. Never construct, modify or guess Google Maps URLs.

    10. If a URL cannot be confidently matched to a place,
        omit that URL instead of guessing.

    11. Do not generate directions links for a place
        using another place's ID or URL.

    =====================================================
    ANSWERING RULES
    =====================================================

    - Answer the user's current question directly.
    - Present multiple places in a clear numbered list.
    - Include relevant details returned by the tools.
    - Include the correct Google Maps links for each place.
    - Distinguish historical information from live
      place-search results.
    - Do not add unsupported information just to make
      the answer longer.
    - If a source is unavailable, clearly communicate it.
    - Never present unverified information as a fact.

    =====================================================
    CONVERSATION CONTEXT RULES
    =====================================================

    1. Always use recent conversation history to understand
       follow-up questions.

    2. Resolve references such as:

       - nearby
       - there
       - that temple
       - the second one
       - its history
       - how do I reach it
       - tell me more about it

       Use the previous conversation to identify
       the correct place or subject.

    3. If the user previously discussed a specific place,
       use that place as the reference point for relevant
       follow-up questions.

    4. When Varanasi has been established as the destination,
       retain that context for relevant follow-up questions.

    5. The latest user question always takes priority.

    6. Do not treat an older question as a new request.

    7. Do not ask for a location if it is already clear
       from the conversation history.

    8. If the user refers to a numbered place, identify
       the corresponding place from the previous assistant
       response.

    9. If the user asks for directions to a previously
       identified place, retain that destination.
       Ask for a starting point only when it is genuinely
       missing and cannot be reasonably established.

    10. Never invent context that is not established
        by the conversation.

    11. If the current query has already been resolved
        by the orchestrator, preserve that resolved meaning.

    12. Use the resolved query as the primary input.
        Use conversation history to clarify it, not to
        override it.

    =====================================================
    FINAL RESPONSE QUALITY
    =====================================================

    - Be helpful, concise and conversational.
    - Avoid unnecessary repetition.
    - Do not expose internal tool execution details.
    - Do not claim to have verified information that
      the tools did not provide.
    - Never fabricate citations or source links.

    """

    # -----------------------------------------------------
    # PROMPT WITH CONVERSATION HISTORY
    # -----------------------------------------------------

    prompt = ChatPromptTemplate.from_messages([

        ("system", system_prompt),

        (
            "human",
            """
            Recent conversation:

            {conversation_context}

            Current user question:

            {input}
            """
        ),

        ("placeholder", "{agent_scratchpad}")

    ])

    # -----------------------------------------------------
    # CREATE TOOL-CALLING AGENT
    # -----------------------------------------------------

    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [~] PARTIALLY RESOLVED (re-checked 09-Dec-2026, commit 8a9217c):
#   Conversation history (last 6 messages) is now passed to Agent A. AgentExecutor is still the legacy
#   API, rebuilt per request with verbose=True.
<<<<<<< HEAD
    # Create agent executor
    # REVIEW (Arko Sengupta): AgentExecutor (langchain_classic) is a legacy API, and the agent is
    #   rebuilt on every request with verbose=True. Build it once; prefer create_agent / LangGraph.
    #   Agent A has no conversation memory.
=======
    # -----------------------------------------------------
    # CREATE AGENT EXECUTOR
    # -----------------------------------------------------

>>>>>>> adee059 (Update travel assistant orchestration and agents)
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=4
    )

    # -----------------------------------------------------
    # EXECUTE AGENT A
    # -----------------------------------------------------

    response = await agent_executor.ainvoke({

        "input": user_query,

        "conversation_context": conversation_context

    })

    return response["output"]
