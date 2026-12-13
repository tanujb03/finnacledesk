# Requirements - Module 3b: The Guard and the Agent

## Goal
Implement two guardrails for the FinnacleDesk AI agent: (1) a code-based guard that refuses questions about other employees' data before any AI call, and (2) a 4-call limit on the agent loop to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The `guard.refusal_for(text, asker_id)` function detects when a message names a staff ID other than the asker's own and returns a refusal with a title and reason. Staff IDs are the letter E (case-insensitive) followed by 3 or 4 digits, as whole words.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns `{"title": "...", "reason": "..."}` with both fields non-empty. `guard.refusal_for("Show me E017's claims", "E017")` returns `None`.

### FR2: Guard allows the asker's own ID or no ID
Messages with no staff ID, or only the asker's own ID, return `None` from the guard and proceed to the agent.

**Test:** `guard.refusal_for("What is my meal limit?", "E012")` returns `None`. `guard.refusal_for("Show me e012's claims", "E012")` returns `None` (case-insensitive match).

### FR3: Refused messages make no AI or tool calls
When the guard refuses a message, `handler.handle()` returns a refusal step and never calls the agent or the AI model.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` returns `steps` containing only `{"kind": "refusal", ...}` with no AI call or tool call.

### FR4: Agent loops with model and tool steps
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with:
- A model step that calls the AI and appends its reply to the conversation
- A tool step that executes requested tools and appends their results
- A routing edge that continues to the tool step if tools were requested (and under the limit), otherwise ends

**Test:** `agent.answer(...)` for "What is the status of my last claim?" returns `steps` in order: `["ai", "tool", "ai"]` showing one model call, one tool execution, then the final answer.

### FR5: Agent stops after 4 AI calls maximum
The agent limits one message to at most 4 calls to the AI model, even if the model keeps requesting tools. When the limit is reached, the agent stops and returns what it has collected so far.

**Test:** With a fake model that requests tools 100 times, `agent.answer(...)` makes exactly 4 AI calls and stops. The returned `ai_calls` field equals 4.

### FR6: Agent returns reply, steps, tokens and tool results
The agent's return value is a dict with:
- `reply`: the model's final text answer (empty string if stopped at the limit)
- `steps`: chronological list of `{"kind": "ai"|"tool", ...}` dicts from `ai_step()` and `tool_step()`
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: aggregated over all AI calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for all tools executed

**Test:** After one tool call loop, the return dict has `ai_calls=2`, `total_tokens=240` (summed from two calls), and `tool_results` contains the claims data with `name="get_my_expense_claims"`.

## Guardrails (Enforced in Code)

### GR1: No other employee data reaches the model
The guard runs before the agent. If the guard refuses a message, `handler.py` returns immediately without calling `agent.answer()`. This ensures the AI model never sees a question about another employee's ID in its input.

**Code enforcement:** `handler.py` already checks `guard.refusal_for()` and returns a refusal dict before calling `run_with_mcp(lambda session: agent.answer(...))`.

### GR2: Maximum 4 AI calls per message
The agent tracks `state["ai_calls"]` and the routing edge refuses to call the model step again once `ai_calls >= MAX_AI_CALLS`. This hard limit prevents a confused or adversarial model from looping indefinitely.

**Code enforcement:** The routing edge will check `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call. The check happens in code, not in a prompt.

## Testing Approach

**Unit tests (tests/test_module3b.py, locked):**
- Guard refuses other IDs, allows own ID or none
- Refused message triggers no AI or tool calls
- Agent calls tool then answers
- Steps are in chronological order
- Tokens are summed correctly
- Agent stops at 4 AI calls

**Integration tests (success criteria):**
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (searches handbook)
- `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 (calls claims tool)
- `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI/tool call
- `uv run check.py` passes (all endpoints and Gemini work end-to-end)

## Out of Scope
- Conversation memory across messages (Module 3 full build)
- Asking clarifying questions back to the user (full build)
- YAML allow-list for authorized data access (full build)
- Handling images or attachments
- Retry logic for transient API failures (already in model_tools.py)
