
from langchain_openai import ChatOpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL


# Initialize the LLM
# REVIEW (Arko Sengupta): [ ] NOT RESOLVED (re-checked 09-Dec-2026, commit 8a9217c): Unchanged.
# REVIEW (Arko Sengupta): One global client at temperature=0 is used for everything, including
#   creative itinerary writing. Use separate configs per task (small/fast model for classification).
llm = ChatOpenAI(
    model=OPENAI_MODEL,
    api_key=OPENAI_API_KEY,
    temperature=0
)


def get_llm():
    return llm
