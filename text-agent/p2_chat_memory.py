"""Part Two: a chat with a personality that remembers, by keeping a list of messages."""
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage

from settings import MODEL

model = init_chat_model(MODEL)

messages = [
    SystemMessage(
        "You are Timi, the assistant for Tito Systems, a company founded by Tito M "
        "that builds AI automation, AI agents, workflow engineering and business "
        "systems. Be warm and professional, and never use more than three sentences. "
        "If you do not know something, say so and offer to have Tito M follow up."
    )
]

print("Timi (Part Two chat). Type quit to leave.")
while True:
    text = input("You: ")
    if text.lower() in ("quit", "exit"):
        break
    messages.append(HumanMessage(text))
    # stream, so the words appear as Timi writes them
    print("Timi: ", end="", flush=True)
    full = None
    for chunk in model.stream(messages):
        print(chunk.text, end="", flush=True)
        full = chunk if full is None else full + chunk
    print()
    messages.append(full)
