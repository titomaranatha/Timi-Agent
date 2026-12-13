"""Part Four: load every .txt and .pdf in documents/, split, embed, and store.
Run it once, and again whenever the documents change."""
import shutil

from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader, TextLoader
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from settings import COLLECTION, DB_DIR, DOCS_DIR

docs = DirectoryLoader(
    str(DOCS_DIR), glob="**/*.txt",
    loader_cls=TextLoader, loader_kwargs={"encoding": "utf-8"},
).load()
docs += DirectoryLoader(str(DOCS_DIR), glob="**/*.pdf", loader_cls=PyPDFLoader).load()
print(len(docs), "documents loaded")

chunks = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=60).split_documents(docs)

# Start fresh so removed documents do not linger.
shutil.rmtree(DB_DIR, ignore_errors=True)
Chroma.from_documents(
    documents=chunks,
    embedding=FastEmbedEmbeddings(),
    persist_directory=DB_DIR,
    collection_name=COLLECTION,
)
print("Stored", len(chunks), "chunks in chroma_db")
