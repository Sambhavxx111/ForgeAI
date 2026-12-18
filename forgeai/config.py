"""Centralized, secret-safe runtime configuration."""
from __future__ import annotations
import importlib.util
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def load_project_environment() -> bool:
    """Load the repository .env regardless of the caller's working directory."""
    if not ENV_FILE.is_file():
        return False
    try:
        from dotenv import load_dotenv
    except ImportError:
        return False
    load_dotenv(ENV_FILE, override=False)
    return True


def runtime_diagnostic() -> dict[str, object]:
    """Return safe configuration status; deliberately never includes secrets."""
    load_project_environment()
    return {
        "env_found": ENV_FILE.is_file(),
        "gemini_key_loaded": bool(os.getenv("GEMINI_API_KEY")),
        "selected_provider": os.getenv("FORGEAI_LLM_PROVIDER", "fallback").lower(),
        "gemini_model": os.getenv("FORGEAI_GEMINI_MODEL", "gemini-3.5-flash"),
        "google_genai_available": importlib.util.find_spec("google.genai") is not None,
        "sentence_transformers_available": importlib.util.find_spec("sentence_transformers") is not None,
        "faiss_available": importlib.util.find_spec("faiss") is not None,
    }
