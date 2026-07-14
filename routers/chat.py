from fastapi import APIRouter
from schemas import ChatRequest, ChatResponse
from agent.graph import run_agent

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint consumed by the React AI Assistant panel.
    Passes the message + conversation history to the LangGraph ReAct agent
    and returns the agent's reply (which may have called one or more tools).
    """
    history = [msg.model_dump() for msg in (request.history or [])]

    # Enrich the user message with context if hcp_id/interaction_id provided
    context_prefix = ""
    if request.hcp_id:
        context_prefix += f"[Context: hcp_id={request.hcp_id}] "
    if request.interaction_id:
        context_prefix += f"[Context: interaction_id={request.interaction_id}] "

    full_message = context_prefix + request.message

    result = await run_agent(full_message, history)

    return ChatResponse(
    reply=result["reply"],
    interaction=result.get("interaction")
)
