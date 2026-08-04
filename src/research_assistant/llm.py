"""Thin client for a locally-running Ollama instance.

Every call in this module talks to OLLAMA_HOST (default localhost:11434) and
nothing else. This is the only component allowed to see full document text,
which is why it must never be swapped for a hosted API.
"""
import requests

from research_assistant.config import Config


class LocalLLM:
    def __init__(self, config: Config):
        self.host = config.ollama_host.rstrip("/")
        self.chat_model = config.ollama_chat_model
        self.embed_model = config.ollama_embed_model

    def chat(self, system: str, user: str) -> str:
        resp = requests.post(
            f"{self.host}/api/chat",
            json={
                "model": self.chat_model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "stream": False,
            },
            timeout=300,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]

    def embed(self, text: str) -> list[float]:
        resp = requests.post(
            f"{self.host}/api/embeddings",
            json={"model": self.embed_model, "prompt": text},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["embedding"]
