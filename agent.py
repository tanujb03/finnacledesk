"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph. Lists use operator.add to accumulate items across nodes."""
    conversation: Annotated[list[types.Content], operator.add]
    reply: str
    steps: Annotated[list[dict], operator.add]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: Annotated[list[dict], operator.add]
    # Additional fields needed by nodes but not part of return value
    session: ClientSession
    asker_id: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    async def model_step(state: AgentState) -> dict:
        """Call the AI model and update conversation, reply, and counters."""
        # Get the MCP tools available
        tools = await list_tools(state["session"])
        
        # Call the model with current conversation
        result = await call_model(state["conversation"], tools)
        
        # Create the step record
        step = ai_step(state["ai_calls"] + 1, result)
        
        # Return updates to state
        return {
            "conversation": [result["content"]],  # Append model's reply
            "reply": result["text"],  # Update with latest answer
            "steps": [step],  # Append AI step
            "ai_calls": state["ai_calls"] + 1,  # Increment counter
            "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
        }
    
    async def tool_execution_step(state: AgentState) -> dict:
        """Execute requested tools and update conversation with results."""
        # Get the last message (from the model)
        last_msg = state["conversation"][-1]
        
        # Extract tool calls from the message
        tool_calls = [part.function_call for part in last_msg.parts if part.function_call]
        
        # Execute each tool
        calls_and_results = []
        steps_list = []
        tool_results_list = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Create step record
            step = make_tool_step(call.name, result, seconds)
            steps_list.append(step)
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
            
            # Collect for return value
            tool_results_list.append({"name": call.name, "data": result})
        
        # Create the tool reply message for Gemini
        reply_msg = tool_reply(calls_and_results)
        
        return {
            "conversation": [reply_msg],  # Append tool results
            "steps": steps_list,  # Append all tool steps
            "tool_results": tool_results_list,  # Append all tool data
        }
    
    def should_continue(state: AgentState) -> str:
        """Route to tool step if tools requested and under limit, otherwise end."""
        # Check limit first (hard safety)
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if model requested tools
        last_msg = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_msg.parts)
        
        if has_tool_calls:
            return "tool_execution_step"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_execution_step", tool_execution_step)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_execution_step", "model_step")
    
    # Compile
    app = graph.compile()
    
    # Create initial state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
