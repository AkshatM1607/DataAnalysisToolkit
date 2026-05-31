"""
LLM Provider Module — Abstraction layer for AI model access.

WHY THIS FILE EXISTS:
- Provides a unified interface to call any LLM (Gemini, Ollama).
- Uses the STRATEGY PATTERN: swap providers without changing calling code.
- Includes retry logic, error handling, and token management.

SUPPORTED PROVIDERS:
1. Google Gemini (free tier: 15 requests/min, 1M tokens/min)
   - Uses the NEW google-genai SDK (the old google.generativeai is deprecated).
   - Requires API key from https://aistudio.google.com/app/apikey
2. Ollama (completely free, runs locally)
   - Requires Ollama installed + a model pulled (e.g., llama3)
   - Works offline, no API key needed.
"""

import time
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.3) -> str:
        """Generate a response from the LLM."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is currently available."""
        pass


class GeminiProvider(LLMProvider):
    """
    Google Gemini provider using the NEW google-genai library.

    FREE TIER LIMITS (very generous):
    - 15 requests per minute
    - 1 million tokens per minute
    - 1,500 requests per day
    """

    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash"):
        self.api_key = api_key
        self.model_name = model_name
        self._client = None

    def _get_client(self):
        """Lazy-initialize the Gemini client using the new google-genai SDK."""
        if self._client is None:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "google-genai package not installed. "
                    "Run: pip install google-genai"
                )
        return self._client

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.3) -> str:
        """
        Generate response using Gemini via the new google-genai SDK.
        """
        client = self._get_client()

        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        # Retry up to 3 times (handles rate limiting)
        last_error = None
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=self.model_name,
                    contents=full_prompt,
                    config={
                        "temperature": temperature,
                        "max_output_tokens": 4096,
                    },
                )
                return response.text
            except Exception as e:
                last_error = e
                error_msg = str(e).lower()
                # Only retry on rate limit / quota errors
                if "429" in str(e) or "quota" in error_msg or "resource_exhausted" in error_msg or "rate" in error_msg:
                    wait_time = (attempt + 1) * 10
                    logger.warning(f"Rate limited. Retrying in {wait_time}s... (Error: {e})")
                    time.sleep(wait_time)
                else:
                    # Non-retryable error — raise immediately
                    logger.error(f"Gemini error: {e}")
                    raise

        raise RuntimeError(
            f"Failed after 3 retries due to rate limiting. "
            f"Last error: {last_error}\n\n"
            f"This usually means your free tier quota is exhausted. "
            f"Wait a few minutes and try again, or switch to Ollama."
        )

    def is_available(self) -> bool:
        """Check if Gemini API key is set and valid."""
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return False
        try:
            self._get_client()
            return True
        except Exception:
            return False


class OllamaProvider(LLMProvider):
    """
    Ollama provider — runs LLMs locally on your machine.

    SETUP:
    1. Install Ollama: https://ollama.ai
    2. Pull a model: ollama pull llama3
    3. Ollama runs automatically on port 11434
    """

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3"):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.3) -> str:
        """Generate response using Ollama's local API."""
        import requests

        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json().get("response", "")
        except requests.ConnectionError:
            raise ConnectionError(
                "Cannot connect to Ollama. Make sure Ollama is running.\n"
                "Start it with: ollama serve"
            )
        except Exception as e:
            raise RuntimeError(f"Ollama error: {e}")

    def is_available(self) -> bool:
        """Check if Ollama is running locally."""
        try:
            import requests
            response = requests.get(f"{self.base_url}/api/tags", timeout=3)
            return response.status_code == 200
        except Exception:
            return False


def get_llm_provider(provider: str = None) -> LLMProvider:
    """
    Factory function to create the appropriate LLM provider.

    WHY A FACTORY?
    - The rest of the code just calls get_llm_provider() and gets whichever
      provider is configured. It doesn't need to know if it's Gemini or Ollama.
    - This is the FACTORY PATTERN — a common software design pattern.

    Args:
        provider: Override the config. "gemini" or "ollama".

    Returns:
        An LLMProvider instance ready to use.
    """
    from config.settings import llm_config

    provider = provider or llm_config.PROVIDER

    if provider == "gemini":
        return GeminiProvider(
            api_key=llm_config.GEMINI_API_KEY,
            model_name=llm_config.GEMINI_MODEL,
        )
    elif provider == "ollama":
        return OllamaProvider(
            base_url=llm_config.OLLAMA_BASE_URL,
            model=llm_config.OLLAMA_MODEL,
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}. Use 'gemini' or 'ollama'.")
