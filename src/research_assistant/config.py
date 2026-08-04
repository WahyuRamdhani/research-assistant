import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    ollama_host: str
    ollama_chat_model: str
    ollama_embed_model: str
    source_dir: str
    chroma_dir: str
    google_api_key: str
    google_cse_id: str


def load_config() -> Config:
    return Config(
        ollama_host=os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
        ollama_chat_model=os.environ.get("OLLAMA_CHAT_MODEL", "llama3.1"),
        ollama_embed_model=os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
        source_dir=os.environ.get("SOURCE_DIR", "./data/sources"),
        chroma_dir=os.environ.get("CHROMA_DIR", "./chroma_db"),
        google_api_key=os.environ.get("GOOGLE_API_KEY", ""),
        google_cse_id=os.environ.get("GOOGLE_CSE_ID", ""),
    )
