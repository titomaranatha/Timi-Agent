"""Part Five: the supervisor. Timi at the front desk routes to the specialists."""
import sys

from langchain.agents import create_agent
from langchain.messages import HumanMessage

from settings import MODEL
from specialists import ask_knowledge_expert, ask_solutions_architect

front_desk = create_agent(
    MODEL,
    tools=[ask_knowledge_expert, ask_solutions_architect],
    system_prompt=(
        "You are Timi, the front desk for Tito Systems. You do not answer company "
        "questions from memory. Ask the right specialist, then reply to the client "
        "in three or four friendly sentences."
    ),
)

question = " ".join(sys.argv[1:]) or (
    "I run a logistics company in Lagos. My staff copy delivery details from WhatsApp "
    "into a spreadsheet by hand. Which of your services fit, and what would a plan look "
    "like? Also, my budget is 2,000 dollars, what is that in naira?"
)
result = front_desk.invoke({"messages": [HumanMessage(question)]})

for message in result["messages"]:
    for call in getattr(message, "tool_calls", None) or []:
        print(f"  (front desk asked {call['name']}: {call['args']})")
print("\nTimi:", result["messages"][-1].text)
