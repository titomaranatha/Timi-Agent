"""Part Six: Timi answers web calls and incoming phone calls.

  uv run agent.py download-files   # once
  uv run agent.py console          # talk in your terminal
  uv run agent.py dev              # connect to LiveKit Cloud
"""
from livekit import agents, rtc
from livekit.agents import AgentServer

from timi_voice import Timi, build_session

server = AgentServer()



@server.rtc_session(agent_name="timi")
async def timi_inbound(ctx: agents.JobContext):
    """Web calls and incoming phone calls."""
    session = build_session()
    await session.start(room=ctx.room, agent=Timi())
    participant = await ctx.wait_for_participant()
    if participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP:
        print("Phone call from", participant.attributes.get("sip.phoneNumber", "unknown"))
    await session.generate_reply(
        instructions="Greet the caller warmly, say you are Timi from Tito Systems, "
        "and ask how you can help."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
