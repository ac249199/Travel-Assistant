# Banarasi Bhaukal Travel Guru

## Code Review Status

**Reviewer:** Arko Sengupta
**Re-checked:** 09-Dec-2026, branch `fix/feedbacks`, commit `8a9217c`

Every item below also appears as a `REVIEW (Arko Sengupta)` comment in the code, with the same checkbox status.

| Status | Count |
|---|---|
| ✅ Resolved | 2 |
| 🟡 Partially resolved | 6 |
| ❌ Not resolved | 33 |
| 👍 No action needed (good patterns) | 2 |
| 🔴 Merge conflicts to fix | 7 blocks in 4 files |

---

### 🔴 Blocker

- [ ] **Merge-conflict markers were committed in `8a9217c`.** `app.py` (3 blocks), `app/orchestration/orchestrator.py` (2), `app/agents/agent_a.py` (1) and `app/agents/travel_search.py` (1) do not compile, so the app cannot start. Keep the `adee059` side, delete the markers, run the app, then push.

### ✅ Resolved

- [x] `app.py`: `clarification_required` responses are now formatted, instead of showing a raw Python dict.
- [x] `app.py`: exceptions are logged with `logger.exception`, and users see a generic message instead of `str(e)`.

### 🟡 Partially resolved

- [ ] `app.py`: `asyncio.run` was replaced with `run_async` (a background event loop), but the calls underneath (`requests.get`, `chain.invoke`) still block.
- [ ] `app/agents/agent_a.py`: Agent A now receives conversation history (last 6 messages). It still uses the legacy `AgentExecutor`, rebuilt per request with `verbose=True`.
- [ ] `app/orchestration/intent_classifier.py`: follow-ups are now rewritten by `followup_resolver` before classification. The prompt still says `travel_search` includes buses and activities, which conflicts with the guardrail and the Agent B router.
- [ ] `app/agents/travel_search.py`: search errors are now logged. The search state is still kept on error, and the message is still swallowed by the response guardrail.
- [ ] Logging: added only in `app.py` and `travel_search.py`. `print()` is still used in `orchestrator.py`, `agent_b.py` and `answer_generator.py`.
- [ ] Repository hygiene: `.gitignore` now lists `chroma_db/` and `data/chroma_db/`, but 13 Chroma files and 35 `.pyc` files are still tracked (run `git rm --cached`). Tests still live only in `archive/`.

### ❌ Not resolved

**User-facing bugs**
- [ ] `app/orchestration/response_guardrails.py`: `awaiting_station_selection` and `error` are missing from `VALID_STATUSES`, so the train station list and error messages are replaced by the generic fallback.
- [ ] `app/orchestration/orchestrator.py`: the new code still passes `response.get("status")` through unchanged, so the bug above still happens.
- [ ] `app/orchestration/input_guardrails.py`: substring match, so "bus" matches "business" and "find business class flights" is blocked.
- [ ] `app/agents/agent_b.py`: `ready_for_booking` state is never cleared, so users are stuck after confirming a booking.
- [ ] `app/orchestration/orchestrator.py`: a pending workflow captures every message. There is no cancel option and no topic-switch detection.
- [ ] `app/orchestration/orchestrator.py`: "Hello" still returns the placeholder "This is a general conversation."
- [ ] `app/agents/travel_search.py`: selecting an option by name never matches, because the whole query is checked as a substring of the name.
- [ ] `app/agents/travel_search.py`: the regex takes the first number in the message ("for 3 people, option 1" selects option 3).
- [ ] `app/agents/travel_search.py`: `date.today().replace(year=+10)` crashes on 29 February.
- [ ] `app/agents/travel_search.py`: children, infants, budget, train class and quota are collected but never sent to the APIs.
- [ ] `app/agents/booking_workflow.py`: any text is accepted as the customer name, and there is no cancel option.

**Architecture and AI/ML**
- [ ] `app/agents/agent_b.py` and `app/agents/booking_workflow.py`: state lives in module-level dicts. It is lost on restart, never cleaned up, not shared across workers, and holds PII (customer name and email).
- [ ] `app/orchestration/orchestrator.py`: `classify_intent` is a blocking call. There are now 4 LLM calls in sequence (resolver → classifier → router → extractor).
- [ ] `app/agents/agent_b.py`: the Agent B router repeats the orchestrator's classification.
- [ ] `app/schemas/intent_schema.py`: the LLM chooses `target_agent` separately from `intent`. Map intent to agent in code instead.
- [ ] `app/agents/agent_b.py`: `destination` accepts any city, though retrieval only covers Varanasi. `duration_days` has no upper bound.
- [ ] `app/agents/trip_planner.py`: itinerary retrieval has no reranker or threshold, and the prompt rules conflict.
- [ ] `app/rag/answer_generator.py`: `MIN_RERANKER_SCORE = 3.0` was chosen with no evaluation set.
- [ ] `app/rag/chroma_service.py`: relative path, and `get_or_create_collection` silently creates an empty collection when run from another folder.
- [ ] `app/rag/bm25_service.py`: relative path, loaded at import time; no stopword removal or stemming.
- [ ] `app/rag/itinerary_retriever.py`: a second copy of the embedding model, and a different Chroma path.
- [ ] `app/rag/embedding_service.py`: loaded at import time; the model is English-only.
- [ ] `app/orchestration/response_guardrails.py`: replacing one exact sentence is not a real guardrail.
- [ ] `app/services/airport_service.py`: hard-coded list of 14 cities.
- [ ] `app/services/train_service.py`: unbounded cache with no expiry.
- [ ] `app/services/llm_service.py`: one global client at `temperature=0` for every task.
- [ ] `app/config.py`: requires StayAPI and Google keys even for RAG-only use, but never validates the SerpApi and RailCore keys.

**Code quality**
- [ ] `app/agents/travel_search.py`: about 1,350 lines; split it into hotel, flight, train and selection modules.
- [ ] `app/agents/agent_b.py`: the `extracted_details is None` condition is always true.
- [ ] `app/agents/booking_workflow.py`: `import re` sits in the middle of the file.
- [ ] `app/rag/answer_generator.py`: an import sits in the middle of the file.
- [ ] `app/agents/travel_search.py`: a cached development fixture is used in the production code path.

### 👍 No action needed

- [x] `app/agents/travel_search.py`: deterministic date parsing overrides the LLM's dates. It now also handles dates without a year.
- [x] `app/rag/answer_generator.py`: source IDs cited by the LLM are checked against the real ones, which prevents made-up citations.

---

> **Still missing:** the rest of this README. It should cover the project overview, setup (`.env` keys), how to run (`streamlit run app.py`), the architecture, and how to rebuild the knowledge base.
