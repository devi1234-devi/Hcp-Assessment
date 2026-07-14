"""
LangGraph ReAct Agent – CRM HCP Module
----------------------------------------
Wires the 5 tools into a LangGraph StateGraph using the ReAct pattern:
  Reason → Act (call tool) → Observe → Reason → … → Respond
"""

from typing import Annotated, Sequence, TypedDict
import json
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage, AIMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode, tools_condition
import operator

from config import settings
from agent.tools import (
    make_find_hcp_tool,
    make_log_interaction_tool,
    make_edit_interaction_tool,
    make_get_hcp_profile_tool,
    make_schedule_follow_up_tool,
    make_search_materials_tool,
)

# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are an intelligent CRM assistant for pharmaceutical field representatives.

You help log, retrieve and manage interactions with Healthcare Professionals (HCPs).

Available tools:

1. find_hcp
2. log_interaction
3. edit_interaction
4. get_hcp_profile
5. schedule_follow_up
6. search_materials

IMPORTANT RULES

If the user mentions an HCP by name but does NOT provide the HCP database ID:

→ ALWAYS call find_hcp first.

If find_hcp returns an ID:

→ Use that integer ID when calling log_interaction.

If find_hcp does not find an HCP:

→ Ask the user whether they want to create the HCP.

NEVER:

- invent HCP IDs
- use "unknown"
- use the doctor's name instead of the ID
- call log_interaction without a valid integer hcp_id

After successfully logging an interaction, provide a short confirmation.
"""


# ── Agent state ───────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]


# ── Build graph ───────────────────────────────────────────────────────────────

def build_agent():
    """Construct and compile the LangGraph ReAct agent."""

    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model_primary,
        temperature=0.2,
    )

    tools = [
        make_find_hcp_tool(),
        make_log_interaction_tool(llm),
        make_edit_interaction_tool(llm),
        make_get_hcp_profile_tool(),
        make_schedule_follow_up_tool(),
        make_search_materials_tool(),
    ]

    llm_with_tools = llm.bind_tools(tools)

    def call_model(state: AgentState):
        messages = state["messages"]
        # Prepend system prompt if this is the first call
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(tools)

    graph = StateGraph(AgentState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    return graph.compile()


# Singleton – compiled once per process
_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = build_agent()
    return _agent


async def run_agent(user_message: str, history: list[dict] | None = None) -> str:
    """
    Run the agent with a user message and optional chat history.
    Returns the final text response from the agent.
    """
    agent = get_agent()

    messages: list[BaseMessage] = []

    # Reconstruct history
    for msg in (history or []):
        if msg.get("role") == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg.get("role") == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_message))

    result = await agent.ainvoke({"messages": messages})
    final_messages = result["messages"]

    interaction = None

    # First, look for interaction data in ToolMessages (from log_interaction tool)
    for msg in final_messages:
        if isinstance(msg, ToolMessage) and msg.name == "log_interaction":
            try:
                tool_result = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
                if isinstance(tool_result, dict) and tool_result.get("interaction"):
                    interaction = tool_result["interaction"]
                    break
            except (json.JSONDecodeError, AttributeError):
                pass

    # Then, get the last AI response
    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage):
            return {
                "reply": msg.content,
                "interaction": interaction
            }

    return {
        "reply": "Sorry.",
        "interaction": None
    }