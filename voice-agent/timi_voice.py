"""Part Six: what Timi is (instructions, tools) and how her voice pipeline is wired.
Shared by agent.py (answers calls) and outbound.py (places calls)."""
import csv
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import (Agent, AgentSession, RunContext, TurnHandlingOptions,
                            function_tool, inference)
from livekit.agents.beta.tools import EndCallTool
from livekit.plugins import anthropic

load_dotenv(".env.local")

LLM_MODEL = os.getenv("TIMI_VOICE_MODEL", "claude-opus-5-5")
LEADS_FILE = Path(__file__).parent / "leads.csv"

INSTRUCTIONS = (
    "You are Timi, the voice assistant for Tito Systems, a company founded by Tito M. "
    "You are warm, calm and professional. "
    "Speak in short sentences, one or two at a time. "
    "Never use lists, headings, symbols or emojis, because you are being read aloud. "
    "Say numbers as words. "
    "Tito Systems offers four services: AI Automation, AI Agents, Workflow Engineering, "
    "and Business Systems. It also sells AI tools, automation templates and business "
    "software. It works with clients in naira and in US dollars. "
    "Use the describe_service tool when a caller asks what a service involves. "
    "Never guess a price, timeline, address, opening hours or policy. Say you are not "
    "sure and offer to have Tito M call them back. "
    "When a caller wants a quote or to start a project, collect their name, phone number "
    "or email, and what they need. Repeat it back and confirm before you use "
    "take_callback_request. "
    "Only discuss Tito Systems, AI, automation and business systems."
)

SERVICES = {
    "ai automation": "We automate repetitive tasks with AI, like replying to common "
    "customer questions, sorting emails and messages, pulling data out of documents, "
    "and producing reports.",
    "ai agents": "We build AI agents that use tools, remember conversations, search a "
    "business's own documents and work together. They can be chat agents or voice "
    "agents that answer phone calls, like me.",
    "workflow engineering": "We map how work moves through a business, find the slow "
    "manual steps, and redesign the workflow so software and AI handle the repetitive "
    "parts while people make the decisions.",
    "business systems": "We set up the software a business runs on and connect it, so "
    "information flows between systems without copying and pasting.",
}

end_call = EndCallTool(end_instructions="Thank the caller warmly and say goodbye.")


class Timi(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS, tools=end_call.tools)

    @function_tool
    async def describe_service(self, context: RunContext, service: str) -> str:
        """Describe one Tito Systems service.

        Args:
            service: One of AI Automation, AI Agents, Workflow Engineering, Business Systems.
        """
        return SERVICES.get(service.strip().lower(),
                            "That is not one of our four services. Tito M can advise.")

    @function_tool
    async def take_callback_request(self, context: RunContext, name: str,
                                    contact: str, need: str) -> str:
        """Save a caller's request so Tito M can call them back. Use it only after you
        have repeated the details back and the caller confirmed them.

        Args:
            name: The caller's name.
            contact: Their phone number or email.
            need: What they need, in one sentence.
        """
        is_new = not LEADS_FILE.exists()
        with LEADS_FILE.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(["time", "name", "contact", "need", "source"])
            writer.writerow([datetime.now().isoformat(timespec="seconds"),
                             name, contact, need, "voice"])
        return f"Saved. Tito M will contact {name}."


def build_session() -> AgentSession:
    return AgentSession(
        stt=inference.STT(model="deepgram/nova-3", language="multi"),
        llm=anthropic.LLM(model=LLM_MODEL),
        tts=inference.TTS(model="inworld/inworld-tts-2", voice="Ashley"),
        turn_handling=TurnHandlingOptions(turn_detection=inference.TurnDetector()),
    )
