"""Part Four: search the store without the model, to see what comes back."""
import sys

from knowledge import search_knowledge

question = " ".join(sys.argv[1:]) or "What services do you offer?"
print(search_knowledge.invoke({"query": question}))
