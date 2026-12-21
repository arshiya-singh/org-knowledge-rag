"""OpenAI-compatible clients for OpenRouter and local LM Studio."""
import os

from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_openai import ChatOpenAI

from .data import MODEL

# Keep a single process below the free tier's 20 requests per minute.
_LIMIT = InMemoryRateLimiter(requests_per_second=0.3, max_bucket_size=1)


def local_model():
    """Use the loopback server only. Never fall back to a hosted model."""
    return ChatOpenAI(
        api_key=os.getenv("LM_STUDIO_API_KEY") or "lm-studio",
        base_url="http://127.0.0.1:1234/v1",
        model=os.getenv("LM_STUDIO_MODEL") or "google/gemma-4-e4b",
        temperature=0, max_retries=0, timeout=180, use_responses_api=False,
    )


def chat_model():
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise ValueError("Set OPENROUTER_API_KEY in .env and restart the notebook kernel. "
                         "For local retrieval without a key run: python -m src.benchmark")
    if not MODEL.endswith(":free"):
        raise ValueError("Choose an OPENROUTER_MODEL ending in :free to avoid billed requests.")
    return ChatOpenAI(
        api_key=key, base_url="https://openrouter.ai/api/v1",
        model=MODEL, temperature=0, max_retries=0, timeout=120,
        use_responses_api=False, rate_limiter=_LIMIT,
        extra_body={"provider": {"require_parameters": True}},
    )
