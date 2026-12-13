"""Part Three: the complete terminal agent. Streaming, memory, tools, a limit,
and approval before Timi passes a client request to Tito M."""
from langchain.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from settings import MAX_INPUT_CHARS
from timi import build_agent

agent = build_agent(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "terminal"}}
shown_calls = set()  # so a tool line is printed once, even after a resume


def run(payload):
    """Stream one turn. Returns the interrupt if Timi is waiting for approval."""
    for step in agent.stream(payload, config=config, stream_mode="updates"):
        for node, update in step.items():
            if node == "__interrupt__":
                return update[0]
            for message in (update or {}).get("messages", []):
                for call in getattr(message, "tool_calls", None) or []:
                    if call["id"] not in shown_calls:
                        shown_calls.add(call["id"])
                        print(f"  (using {call['name']} {call['args']})")
                if node == "model" and message.text:
                    print("Timi:", message.text)
    return None


print("Timi from Tito Systems is ready. Type quit to leave.")
while True:
    text = input("\nYou: ").strip()
    if text.lower() in ("quit", "exit"):
        break
    if not text:
        continue
    if len(text) > MAX_INPUT_CHARS:
        print("Timi: That message is too long. Please send a shorter one.")
        continue
    interrupt = run({"messages": [HumanMessage(text)]})
    while interrupt is not None:
        request = interrupt.value["action_requests"][0]
        print(f"\n  Timi wants to call {request['name']} with {request['args']}")
        answer = input("  Allow it? (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            decision = {"type": "approve"}
        else:
            decision = {"type": "reject", "message": "The owner did not approve this."}
        interrupt = run(Command(resume={"decisions": [decision]}))
