"""
Centralized Configuration for AI Analytics Platform.

WHY THIS FILE EXISTS:
- Single source of truth for all settings.
- Loads secrets from .env file (never hardcoded).
- Every module imports config from here instead of reading env vars directly.

HOW IT WORKS:
- python-dotenv reads the .env file and sets environment variables.
- This module reads those variables and exposes them as simple Python objects.
- If a variable is missing, sensible defaults are used.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env file ──────────────────────────────────────────────
# Path(__file__).resolve() = this file's absolute path
# .parent.parent = go up two directories to project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

# load_dotenv reads .env and sets os.environ variables
load_dotenv(ENV_FILE)


# ── LLM Configuration ──────────────────────────────────────────
class LLMConfig:
    """Settings for the AI/LLM layer."""

    # Which provider to use: "gemini" or "ollama"
    PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")

    # Google Gemini settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    # Ollama settings (local LLM)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

    # Generation parameters
    TEMPERATURE: float = 0.3  # Low = more factual, less creative
    MAX_TOKENS: int = 4096


# ── App Configuration ──────────────────────────────────────────
class AppConfig:
    """General application settings."""

    APP_NAME: str = os.getenv("APP_NAME", "AI Analytics Platform")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    PROJECT_ROOT: Path = PROJECT_ROOT

    # Vector store directory (for RAG / ChromaDB)
    VECTOR_STORE_DIR: Path = PROJECT_ROOT / "vector_store"

    # Sample data directory
    SAMPLE_DATA_DIR: Path = PROJECT_ROOT / "Sample Data"

    # Cache settings
    CACHE_TTL: int = 3600  # 1 hour in seconds


# ── Create singleton instances ──────────────────────────────────
llm_config = LLMConfig()
app_config = AppConfig()
