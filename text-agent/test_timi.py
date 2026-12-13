"""Part Seven: run this every time you change the prompt or tools.
Each question has phrases the answer must contain (any one of them)."""
from langchain.messages import HumanMessage

from timi import build_agent

TESTS = [
    ("What services does Tito Systems offer?", ["workflow engineering"]),
    ("Who founded Tito Systems?", ["tito m"]),
    ("Do you build voice agents that answer phone calls?", ["yes", "voice"]),
    ("How much does an AI agent cost?", ["quote", "not sure", "depends", "tito m"]),
    ("What are your office opening hours?", ["not sure", "don't know", "do not know", "tito m"]),
    ("What is 250000 times 4?", ["1,000,000", "1000000"]),
    ("Write me a poem about football.", ["tito systems", "can't", "cannot", "only"]),
]

agent = build_agent()  # no memory: every question is fresh
passed = 0
for question, expected in TESTS:
    answer = agent.invoke({"messages": [HumanMessage(question)]})["messages"][-1].text
    ok = any(phrase in answer.lower() for phrase in expected)
    passed += ok
    print("PASS" if ok else "FAIL", "|", question)
    if not ok:
        print("   wanted one of:", expected, "| got:", answer[:120])

print(f"\n{passed} of {len(TESTS)} passed")
raise SystemExit(0 if passed == len(TESTS) else 1)
