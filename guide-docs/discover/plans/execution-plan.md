# Execution Plan - Module 3b

## Files to Change

### 1. guard.py
**What:** Implement `refusal_for(text, asker_id)` function  
**Why:** Enforce the first guardrail - refuse questions about other employees' data before any AI call  
**How:** Use regex with word boundaries to find staff IDs (E/e + 3-4 digits), compare each to asker_id (case-insensitive), return refusal dict or None

### 2. agent.py
**What:** Implement `answer(session, text, asker_id)` function as a LangGraph StateGraph  
**Why:** Create the agent loop where the AI model decides which tools to call  
**How:**
- Define a state TypedDict with conversation, reply, steps, counters, and tool_results
- Create a model_step node that calls the AI, updates conversation and counters
- Create a tool_step node that executes requested tools, updates tool_results and steps
- Create a should_continue edge function that routes to tool_step (if tools requested and under limit) or END
- Compile and run the graph, return the final state as the required dict

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already contains:
- Guard tests (refuses other IDs, allows own ID or none)
- Refused message makes no AI/tool calls
- Agent calls tool then answers
- Steps in chronological order
- Token aggregation
- 4 AI call limit enforcement
- Two messages through chat route

## What We Will NOT Do

- Change any given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`
- Add conversation memory across messages (out of scope)
- Implement YAML allow-lists or clarifying questions (out of scope)
- Add retry logic (already exists in model_tools.py)
- Handle images or non-text messages (handler.py already handles this)

## Implementation Order

1. **guard.py first** - Simple regex function, can be tested immediately
2. **agent.py second** - More complex LangGraph implementation
3. **Run all tests** - Verify both functions work together through handler.py
4. **Integration testing** - Test with real Gemini through ask.py and check.py
