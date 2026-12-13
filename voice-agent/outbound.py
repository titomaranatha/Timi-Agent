"""Part Six: Timi calls a client. Run it alongside agent.py:  uv run outbound.py dev"""
import json
import os

from livekit import agents, api
from livekit.agents import AgentServer

from timi_voice import Timi, build_session

server = AgentServer()


@server.rtc_session(agent_name="timi-outbound")
async def timi_outbound(ctx: agents.JobContext):
    """Calls a client. Start it with:
    lk dispatch create --agent-name timi-outbound --room followup-1 \
      --metadata '{"phone_number": "+234...", "reason": "follow up on their enquiry"}'
    """
    data = json.loads(ctx.job.metadata or "{}")
    phone = data["phone_number"]
    reason = data.get("reason", "follow up on their enquiry")
    session = build_session()
    await session.start(room=ctx.room, agent=Timi())
    await ctx.api.sip.create_sip_participant(
        api.CreateSIPParticipantRequest(
            room_name=ctx.room.name,
            sip_trunk_id=os.environ["SIP_OUTBOUND_TRUNK_ID"],
            sip_call_to=phone,
            participant_identity=phone,
            wait_until_answered=True,
        )
    )
    await session.generate_reply(
        instructions=f"Say you are Timi calling from Tito Systems to {reason}."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
