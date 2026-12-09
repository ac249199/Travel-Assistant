
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [~] PARTIALLY RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): .gitignore
#   now lists chroma_db/ and data/chroma_db/, but 13 Chroma files and 35 .pyc files are still tracked
#   (run git rm --cached). Still no README - commit 8a9217c is named 'readme' but adds none. Tests are
#   still only in archive/.
<<<<<<< HEAD
# REVIEW (Arko Sengupta): Repo-level notes: no README (despite the 'added read me' commit); .pyc files
#   are committed (remove with git rm --cached); two Chroma DBs (./chroma_db and data/chroma_db) plus
#   .npy/PDF build artifacts are committed; all tests live in archive/ and most have no asserts.
=======
import logging
import uuid

>>>>>>> adee059 (Update travel assistant orchestration and agents)
import streamlit as st

from app.orchestration.orchestrator import orchestrate
from app.services.async_runner import run_async


# ---------------------------------
# LOGGING CONFIGURATION
# ---------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Banarasi Bhaukal Travel Guru",
    page_icon="🧭",
    layout="centered"
)


# ---------------------------------
# SIMPLE CSS
# ---------------------------------

st.markdown("""
<style>

.main .block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.stChatMessage {
    border-radius: 12px;
}

h1 {
    font-size: 30px;
}

.chat-subtitle {
    color: #888888;
    font-size: 14px;
    margin-top: -15px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------
# NEW CHAT
# ---------------------------------

def start_new_chat():

    st.session_state.conversation_id = str(uuid.uuid4())
    st.session_state.messages = []


# ---------------------------------
# HEADER
# ---------------------------------

header_col1, header_col2 = st.columns([4, 1])

with header_col1:
    st.title("Banarasi Bhaukal Travel Guru")

with header_col2:
    st.button(
        "＋ New Chat",
        on_click=start_new_chat,
        use_container_width=True
    )

st.divider()


# ---------------------------------
# WELCOME MESSAGE
# ---------------------------------

if not st.session_state.messages:

    st.markdown("### Namaste! Welcome 👋")

    st.write(
        "I can help you explore Varanasi, plan your trip "
        "and search for hotels, flights and trains."
    )

    st.caption("Try asking:")

    suggestions = [
        "Tell me about Kashi Vishwanath Temple",
        "Plan a 3-day trip to Varanasi",
        "Find hotels in Varanasi",
        "Find a train from Varanasi to Delhi"
    ]

    for suggestion in suggestions:
        st.markdown(f"- {suggestion}")

    st.divider()


# ---------------------------------
# RESPONSE EXTRACTION
# ---------------------------------

# REVIEW (Arko Sengupta): [x] RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): extract_response now
#   formats clarification_required into a readable message.
# REVIEW (Arko Sengupta): For status 'clarification_required' the orchestrator returns only
#   'missing_information', so this falls through to str(response) and the user sees a raw Python dict.
def extract_response(response):

    # Handle non-dictionary responses
    if not isinstance(response, dict):
        return str(response)

    # 1. Handle clarification requests
    if response.get("status") == "clarification_required":

        missing = response.get("missing_information", [])

        if isinstance(missing, str):
            missing = [missing]

        if missing:

            details = "\n".join(
                f"- {item}" for item in missing
            )

            return (
                "I'd be happy to help! I just need a little "
                "more information:\n\n"
                f"{details}\n\n"
                "Please share these details so I can continue."
            )

        return (
            "I need a little more information to help you. "
            "Could you please clarify your request?"
        )

    # 2. Extract normal response
    assistant_response = response.get("response")

    # 3. Handle nested response dictionaries
    if isinstance(assistant_response, dict):

        assistant_response = (
            assistant_response.get("message")
            or assistant_response.get("formatted_message")
            or assistant_response.get("answer")
        )

    # 4. Handle alternative response fields
    if not assistant_response:

        assistant_response = (
            response.get("message")
            or response.get("formatted_message")
            or response.get("answer")
        )

    # 5. Handle error responses
    if not assistant_response and response.get("status") == "error":

        return (
            "Sorry, I couldn't process your request. "
            "Please try again."
        )

    # 6. Prevent raw dictionary output
    if isinstance(assistant_response, dict):

        return (
            "Sorry, I couldn't format the response correctly. "
            "Please try again."
        )

    # 7. Handle list responses
    if isinstance(assistant_response, list):

        return "\n".join(
            str(item) for item in assistant_response
        )

    # 8. Final fallback
    return str(
        assistant_response
        or "Sorry, I couldn't generate a response."
    )


# ---------------------------------
# RESPONSE DISPLAY
# ---------------------------------

def display_response(content):

    content = content.replace(
        "\\==========",
        "=========="
    )

    st.markdown(content)


# ---------------------------------
# DISPLAY CHAT HISTORY
# ---------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        display_response(message["content"])


# ---------------------------------
# CHAT INPUT
# ---------------------------------

user_query = st.chat_input(
    "Ask me anything about Varanasi or your travel plans..."
)


if user_query:

    # ---------------------------------
    # SAVE AND DISPLAY USER MESSAGE
    # ---------------------------------

    st.session_state.messages.append({
        "role": "user",
        "content": user_query
    })

    with st.chat_message("user"):
        st.markdown(user_query)

    # ---------------------------------
    # GET PREVIOUS CONVERSATION HISTORY
    # ---------------------------------

    conversation_history = st.session_state.messages[:-1]

    # ---------------------------------
    # GET RESPONSE FROM ORCHESTRATOR
    # ---------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Planning your experience..."):

            try:

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [~] PARTIALLY RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): asyncio.run
#   replaced with run_async (background event loop), but the calls underneath (requests.get,
#   chain.invoke) are still blocking.
<<<<<<< HEAD
                # REVIEW (Arko Sengupta): asyncio.run inside Streamlit, while most 'async' code
                #   underneath is blocking (requests.get, chain.invoke). Either go fully async or keep
                #   it synchronous.
                response = asyncio.run(
=======
                response = run_async(
>>>>>>> adee059 (Update travel assistant orchestration and agents)
                    orchestrate(
                        user_query=user_query,
                        conversation_id=st.session_state.conversation_id,
                        conversation_history=conversation_history
                    )
                )

                assistant_response = extract_response(response)

# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Merge conflict
#   markers were committed in 8a9217c - this file does not compile and the app cannot start. Keep the
#   adee059 side, delete the markers, run the app, then push.
# REVIEW (Arko Sengupta): [x] RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Exception is now
#   logged with logger.exception and the user sees a generic message.
<<<<<<< HEAD
            # REVIEW (Arko Sengupta): Showing str(e) to users leaks internals. Log the exception and
            #   show a generic message.
            except Exception as e:
=======
            except Exception:
>>>>>>> adee059 (Update travel assistant orchestration and agents)

                # Log complete technical details in terminal
                logger.exception(
                    "Error while processing user query. "
                    "Conversation ID: %s",
                    st.session_state.conversation_id
                )

                # Show a safe message to the user
                assistant_response = (
                    "Sorry, something went wrong while "
                    "processing your request.\n\n"
                    "Please try again in a moment."
                )

        display_response(assistant_response)

    # ---------------------------------
    # SAVE ASSISTANT RESPONSE
    # ---------------------------------

    st.session_state.messages.append({
        "role": "assistant",
        "content": assistant_response
    })
