"""Part Seven: Timi as a web service. Any website, WhatsApp bot or app can POST /chat.
Run: uv run uvicorn api:app --port 8000"""
import logging

from fastapi import FastAPI, HTTPException
from langchain.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field

from settings import MAX_INPUT_CHARS
from timi import build_agent

log = logging.getLogger("timi")
app = FastAPI(title="Timi - Tito Systems assistant")
# No human is watching a web chat, so Timi saves consultation requests without a pause.
# Review leads.csv yourself before contacting anyone.
agent = build_agent(checkpointer=InMemorySaver(), require_approval=False)


class ChatRequest(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=MAX_INPUT_CHARS)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(request: ChatRequest):
    config = {"configurable": {"thread_id": request.thread_id}}
    try:
        result = agent.invoke({"messages": [HumanMessage(request.message)]}, config=config)
    except Exception:
        log.exception("agent failed")
        # A polite message, never a stack trace.
        raise HTTPException(503, "Timi is unavailable right now. Please try again shortly.")
    for message in result["messages"]:
        usage = getattr(message, "usage_metadata", None)
        if usage:
            log.info("tokens in=%s out=%s", usage["input_tokens"], usage["output_tokens"])
    return {"reply": result["messages"][-1].text}
