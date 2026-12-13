"""Part Five, pattern one: planner, then writer. Drafts a LinkedIn post for Tito M."""
import sys

from langchain.agents import create_agent
from langchain.messages import HumanMessage

from settings import MODEL

planner = create_agent(
    MODEL,
    system_prompt=(
        "You are a planner. Given a topic, write an outline of three to five bullet "
        "points for a short social media post. Outline only."
    ),
)
writer = create_agent(
    MODEL,
    system_prompt=(
        "You write LinkedIn posts for Tito M, founder of Tito Systems, an AI automation "
        "and AI agents company. Turn the outline into a clear, confident post under "
        "120 words, ending with one call to action."
    ),
)

topic = " ".join(sys.argv[1:]) or "Why small businesses should automate their WhatsApp replies."
outline = planner.invoke({"messages": [HumanMessage(topic)]})["messages"][-1].text
print("OUTLINE\n" + outline)
post = writer.invoke({"messages": [HumanMessage(outline)]})["messages"][-1].text
print("\nPOST\n" + post)
