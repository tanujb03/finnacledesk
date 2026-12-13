# Requirements Verification Questions - Module 3b

## Question 1: Staff ID format matching
Should the guard match staff IDs in any format variation beyond the examples given (E012, e012)?

**Options:**
A. Match only the exact patterns `E\d{3}` and `e\d{3}` (3 digits exactly)
B. Match variations like `E12`, `E0012`, or `E1` (variable digit count)
C. Match with optional spaces like `E 012` or `e 012`
D. Other (please describe)

**Recommended:** A
**Reason:** The examples (E012, e012) and test file show 3-digit IDs only. Matching exactly prevents false positives.

[Answer]: D -> The letter E, in capitals or not, followed by three or four digits, as a whole word

---

## Question 2: Multiple employee IDs in one message
If a message contains multiple different employee IDs (e.g., "Compare E012's and E015's claims"), should the guard refuse it?

**Options:**
A. Refuse if ANY staff ID mentioned is not the asker's own
B. Refuse only if ALL staff IDs are different from the asker's
C. Allow if the asker's own ID is among those mentioned
D. Other (please describe)

**Recommended:** A
**Reason:** The guardrail states "a question about another employee's claims is refused." Any mention of another ID should trigger refusal.

[Answer]: A

---

## Question 3: Partial matches and word boundaries
Should "E012" match inside a larger string like "FILE012" or "CODE012"?

**Options:**
A. Match only when staff ID appears as a complete word (with word boundaries)
B. Match anywhere in the text, even inside other words
C. Match only when preceded/followed by whitespace or punctuation
D. Other (please describe)

**Recommended:** A
**Reason:** Using word boundaries (\b) prevents false positives from codes that happen to contain the pattern.

[Answer]:A

---

## Question 4: Agent loop termination behavior
When the agent reaches the 4 AI call limit while the model is still requesting tools, what should the agent return?

**Options:**
A. Return empty reply with the steps collected so far
B. Return a default message like "Query limit reached" with the steps
C. Return the last partial state without additional messaging
D. Other (please describe)

**Recommended:** A
**Reason:** The test expects `result["reply"]` might be empty after hitting the limit. Handler.py already has fallback text.

[Answer]: D ->Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

---

## Question 5: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
A. All fields needed for return value: conversation, reply, steps, ai_calls, tokens, tool_results
B. Minimal fields: conversation, ai_calls only (compute others in final step)
C. Only conversation and computed fields in a separate "output" state key
D. Other (please describe)

**Recommended:** A
**Reason:** Each step needs to update specific fields (tokens, steps, tool_results), so they should all be in state.

[Answer]: D -> "The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order."

---

## Question 6: Tool call error handling in the agent
If a tool call fails (raises an exception), should the agent:

**Options:**
A. Continue the loop, pass the error back to the model in tool_reply(), and let the model respond
B. Stop immediately and return the error to the user
C. Retry the tool call once before passing error to model
D. Other (please describe)

**Recommended:** A
**Reason:** The model_tools.py helpers (tool_step) already handle errors gracefully, and tool_reply() accepts exceptions.

[Answer]: A

---

## Assumptions

1. **Case-insensitive matching:** The guard should detect both uppercase (E012) and lowercase (e012) staff IDs, as shown in the test cases.

2. **Regex approach for guard:** A regular expression with word boundaries will efficiently detect staff IDs while avoiding false positives.

3. **State immutability in LangGraph:** We'll return new state dicts from each node rather than mutating the input state, following LangGraph best practices.

4. **Conversation history format:** The conversation will be a list of `types.Content` objects from google.genai, as shown in the agent.py docstring.

5. **Step ordering:** Steps are appended in chronological order: AI call, then tool calls for that iteration, then next AI call, etc.

6. **Token aggregation:** Input and output tokens are summed across all AI calls to provide total usage statistics.
