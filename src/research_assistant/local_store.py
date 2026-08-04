"""Local vector store (Chroma, persisted to disk). No network calls happen
here beyond embedding via the LocalLLM client, which itself only talks to
your local Ollama instance.
"""
from pathlib import Path

import chromadb

from research_assistant.config import Config
from research_assistant.llm import LocalLLM
from research_assistant.loaders import chunk_text, iter_source_files, load_file_text

COLLECTION_NAME = "local_documents"


class LocalStore:
    def __init__(self, config: Config, llm: LocalLLM):
        self.config = config
        self.llm = llm
        self.client = chromadb.PersistentClient(path=config.chroma_dir)
        self.collection = self.client.get_or_create_collection(COLLECTION_NAME)

    def ingest(self, source_dir: Path | None = None) -> int:
        source_dir = source_dir or Path(self.config.source_dir)
        if not source_dir.exists():
            raise FileNotFoundError(f"Source directory not found: {source_dir}")

        # Reset so re-ingesting doesn't duplicate or leave stale chunks around.
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(COLLECTION_NAME)

        count = 0
        for path in iter_source_files(source_dir):
            text = load_file_text(path)
            for i, chunk in enumerate(chunk_text(text)):
                embedding = self.llm.embed(chunk)
                self.collection.add(
                    ids=[f"{path.name}::{i}"],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{"source": path.name}],
                )
                count += 1
        return count

    def query(self, question: str, top_k: int = 5) -> list[dict]:
        embedding = self.llm.embed(question)
        results = self.collection.query(query_embeddings=[embedding], n_results=top_k)
        hits = []
        for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
            hits.append({"text": doc, "source": meta["source"]})
        return hits
