"""Part Two: ask for data, not prose. Turn a messy client message into a clean lead."""
from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from settings import MODEL

model = init_chat_model(MODEL)


class Inquiry(BaseModel):
    client_name: str = Field(description="The name of the person or business asking")
    services: list[
        Literal["AI Automation", "AI Agents", "Workflow Engineering", "Business Systems", "Other"]
    ] = Field(description="Which Tito Systems services they need")
    problem: str = Field(description="What slows their business down, in one sentence")
    budget: float | None = Field(description="Their budget as a number, or null if not given")
    currency: Literal["NGN", "USD"] | None = Field(description="Currency of the budget, or null")


# Claude Opus 5.5 needs json_schema mode for structured output.
structured = model.with_structured_output(Inquiry, method="json_schema")

inquiry = structured.invoke(
    "Hi, I'm Aisha from Bright Pharmacy. We answer the same WhatsApp questions all day "
    "and our stock spreadsheet is a mess. We could spend about 800,000 naira."
)
print(inquiry)
print("Services wanted:", ", ".join(inquiry.services))
