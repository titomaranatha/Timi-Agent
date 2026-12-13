"""Part Four: RAG. Opens the saved Chroma store and exposes a search tool."""
from pathlib import Path

from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_community.embeddings import FastEmbedEmbeddings

from settings import COLLECTION, DB_DIR


# Create the embeddings and store once, at import time, not on every question.
store = Chroma(
    persist_directory=DB_DIR,
    embedding_function=FastEmbedEmbeddings(),
    collection_name=COLLECTION,
)


@tool
def search_knowledge(query: str) -> str:
    """Search the Tito Systems handbook. Use it for any question about the company,
    Tito M, services, products, how to start a project, pricing, hours, payment
    or policies. Returns the matching passages with their source file."""
    results = store.similarity_search(query, k=3)
    if not results:
        return "The handbook has nothing on that."
    return "\n\n".join(
        f"[from {Path(doc.metadata.get('source', 'handbook')).name}"
        + (f", page {doc.metadata['page_label']}" if "page_label" in doc.metadata else "")
        + f"]\n{doc.page_content}"
        for doc in results
    )
