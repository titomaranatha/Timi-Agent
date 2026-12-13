"""Shared settings. Every file imports this first, so the key in .env is loaded once."""
import os

from dotenv import load_dotenv

load_dotenv()

# The main model. Change it here (or in .env) and every agent follows.
MODEL = os.getenv("TIMI_MODEL", "anthropic:claude-opus-5-5")
# A cheaper model for easy background jobs, like summarising old chat history.
SMALL_MODEL = os.getenv("TIMI_SMALL_MODEL", "anthropic:claude-haiku-5-5")

AGENT_NAME = "Timi"
COMPANY = "Tito Systems"
FOUNDER = "Tito M"

# Guardrail: messages longer than this are refused before the model sees them.
MAX_INPUT_CHARS = 4000

# RAG: where the documents and the vector store live.
from pathlib import Path  # noqa: E402

HERE = Path(__file__).parent
DOCS_DIR = HERE / "documents"
DB_DIR = str(HERE / "chroma_db")
COLLECTION = "tito_systems"
