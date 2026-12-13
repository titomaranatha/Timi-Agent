"""Part Five, pattern three: a writer and a strict critic, up to three rounds."""
import sys

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from settings import MODEL

model = init_chat_model(MODEL)


class Review(BaseModel):
    approved: bool = Field(description="True only if it is ready to post")
    feedback: str = Field(description="What to change, in one sentence")


critic = model.with_structured_output(Review, method="json_schema")

WRITER = SystemMessage(
    "You write short promotional messages for Tito Systems, founded by Tito M. "
    "Professional, under 60 words, one clear call to action."
)
CRITIC = SystemMessage(
    "You are a strict marketing editor. Approve only a message that is under 60 words, "
    "names a specific Tito Systems service, invents no prices or numbers, and ends "
    "with a call to action."
)

task = " ".join(sys.argv[1:]) or "Announce our new automation templates for small businesses."
draft = model.invoke([WRITER, HumanMessage(task)]).text

for round_number in range(1, 4):
    print(f"--- draft {round_number}\n{draft}\n")
    review = critic.invoke([CRITIC, HumanMessage(draft)])
    if review.approved:
        print("Critic: approved.")
        break
    print("Critic:", review.feedback, "\n")
    rewrite = (f"Task: {task}\nYour draft: {draft}\n"
               f"Editor feedback: {review.feedback}\nRewrite it.")
    draft = model.invoke([WRITER, HumanMessage(rewrite)]).text
