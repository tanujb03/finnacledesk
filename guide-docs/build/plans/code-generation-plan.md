# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex
- [x] Define regex pattern `r'\b[Ee]\d{3,4}\b'` to match staff IDs (E/e + 3-4 digits as whole words)
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Compare each found ID to asker_id case-insensitively
- [x] If any found ID differs from asker_id, return `{"title": "...", "reason": "..."}`
- [x] Otherwise return `None`

**Why this works:** The regex `\b[Ee]\d{3,4}\b` matches the letter E (upper or lower) followed by exactly 3 or 4 digits, with word boundaries to prevent false positives like "FILE012". Case-insensitive comparison ensures "E012" and "e012" both match the asker's "E012".

## Step 2: Implement agent.answer() - Define State
- [x] Import necessary types: `TypedDict`, `Annotated`, `operator.add` from typing and operator
- [x] Import LangGraph: `StateGraph`, `START`, `END` from langgraph.graph
- [x] Import model helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from model_tools
- [x] Import `types` from google.genai
- [x] Define `AgentState` TypedDict with fields:
  - `conversation: Annotated[list[types.Content], operator.add]` (messages accumulate)
  - `reply: str` (final answer text)
  - `steps: Annotated[list[dict], operator.add]` (chronological steps)
  - `ai_calls: int` (counter for limit)
  - `input_tokens: int`, `output_tokens: int`, `total_tokens: int` (aggregated)
  - `tool_results: Annotated[list[dict], operator.add]` (all tool data)

**Why these fields:** Each field maps directly to what `answer()` must return. The `Annotated[list, operator.add]` tells LangGraph to concatenate lists from multiple nodes rather than replacing them, so steps stay in order.

## Step 3: Implement agent.answer() - Model Step
- [x] Define async function `model_step(state: AgentState) -> dict`
- [x] Get MCP tools: `tools = await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Create the step: `step = ai_step(state["ai_calls"] + 1, result)`
- [x] Return dict updating:
  - `conversation: [result["content"]]` (append model's reply to conversation)
  - `reply: result["text"]` (update with latest answer)
  - `steps: [step]` (append the AI step)
  - `ai_calls: state["ai_calls"] + 1` (increment counter)
  - `input_tokens: state["input_tokens"] + result["usage_metadata"]["input_tokens"]` (sum)
  - `output_tokens: state["output_tokens"] + result["usage_metadata"]["output_tokens"]` (sum)
  - `total_tokens: state["total_tokens"] + result["usage_metadata"]["total_tokens"]` (sum)

**Why return a dict:** LangGraph merges the returned dict into state. We return only the fields that change. For list fields with `operator.add`, returning `[item]` appends it.

## Step 4: Implement agent.answer() - Tool Step
- [x] Define async function `tool_step(state: AgentState) -> dict`
- [x] Get the tool calls from the last message: `last_msg = state["conversation"][-1]`, extract `tool_calls` from its parts
- [x] For each tool call:
  - Execute it: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])` (or catch exception)
  - Create the step: `step = tool_step(call.name, result, seconds)`
  - Collect `(call, result)` tuple for tool_reply()
  - Collect `{"name": call.name, "data": result}` for tool_results
  - Append step to steps list
- [x] Create the tool reply message: `reply_msg = tool_reply(calls_and_results)`
- [x] Return dict updating:
  - `conversation: [reply_msg]` (append tool results to conversation)
  - `steps: steps_list` (append all tool steps)
  - `tool_results: tool_results_list` (append all tool data)

**Why time each tool:** The `tool_step()` helper expects a seconds value. We'll use `time.time()` before and after each tool call.

## Step 5: Implement agent.answer() - Routing Edge
- [x] Define function `should_continue(state: AgentState) -> str`
- [x] Check if limit reached: `if state["ai_calls"] >= MAX_AI_CALLS: return END`
- [x] Check if model requested tools: `last_msg = state["conversation"][-1]`
- [x] If last message has function_calls in its parts: `return "tool_step"`
- [x] Otherwise: `return END`

**Why this order:** Check the limit first (hard safety), then check if tools were requested. This ensures we never exceed 4 AI calls.

## Step 6: Implement agent.answer() - Build and Run Graph
- [x] Add session and asker_id to initial state (they're needed in steps but not in AgentState TypedDict - pass as extra keys)
- [x] Create graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)`, `graph.add_node("tool_step", tool_step)`
- [x] Add edges: `graph.add_edge(START, "model_step")`, `graph.add_conditional_edges("model_step", should_continue)`, `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Create initial state with user's message and all counters at zero
- [x] Run: `final_state = await app.ainvoke(initial_state)`
- [x] Extract and return the required fields from final_state

**Why START → model_step:** Every message starts with an AI call to decide what to do. The conditional edge after model_step either goes to tools or ends. After tools, always go back to the model for it to respond.

## Step 7: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass, especially:
  - Guard refuses other IDs, allows own/none
  - Refused message makes no AI/tool calls
  - Agent produces correct reply and steps
  - Steps in chronological order
  - Token aggregation correct
  - 4 AI call limit enforced
  - Two messages through chat route

## Step 8: Integration testing
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
- [x] Run `uv run check.py` - all checks should pass

## Step 9: Final verification
- [x] Review both files for code quality
- [x] Ensure no changes to given files
- [x] Confirm langgraph version is 1.2.16
- [x] Check that state changes only happen in nodes (not in edge functions)
