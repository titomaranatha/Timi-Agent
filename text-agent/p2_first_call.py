"""Part Two: your first call to the model."""
from langchain.chat_models import init_chat_model

from settings import MODEL

model = init_chat_model(MODEL)
response = model.invoke("Explain what an AI agent is, in two sentences.")
print(response.text)
