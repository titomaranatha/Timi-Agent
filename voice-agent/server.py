"""Part Six: token server for the web Call button. Serves web/ and hands out tokens.
Run: uv run uvicorn server:app --port 8000"""
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from livekit import api

load_dotenv(".env.local")
app = FastAPI()


@app.get("/api/token")
def token():
    identity = f"web-{uuid.uuid4().hex[:8]}"
    room = f"call-{uuid.uuid4().hex[:8]}"
    dispatch = api.RoomConfiguration(agents=[api.RoomAgentDispatch(agent_name="timi")])
    jwt = (
        api.AccessToken()
        .with_identity(identity)
        .with_grants(api.VideoGrants(room_join=True, room=room))
        .with_room_config(dispatch)
        .to_jwt()
    )
    return {"serverUrl": os.environ["LIVEKIT_URL"], "token": jwt}


app.mount("/", StaticFiles(directory="web", html=True), name="web")
