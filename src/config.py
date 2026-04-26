from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    tavily_api_key: str
    llm_api_key: str
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str = ""
    tavily_max_results: int = 5


def load_settings() -> Settings:
    """Load required API keys from .env or the current environment.

    Preferred LLM variables:
    - LLM_API_KEY
    - LLM_MODEL
    - LLM_BASE_URL, optional for OpenAI-compatible providers

    OPENAI_API_KEY, OPENAI_MODEL, and OPENAI_BASE_URL still work as fallbacks.
    """
    load_dotenv(".env")

    tavily_api_key = os.getenv("TAVILY_API_KEY", "").strip()
    llm_api_key = (
        os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or ""
    ).strip()
    llm_model = (
        os.getenv("LLM_MODEL") or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
    ).strip()
    llm_base_url = (
        os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL") or ""
    ).strip()
    max_results = int(os.getenv("TAVILY_MAX_RESULTS", "5"))

    missing = []
    if not tavily_api_key:
        missing.append("TAVILY_API_KEY")
    if not llm_api_key:
        missing.append("LLM_API_KEY")

    if missing:
        raise RuntimeError(
            "Missing required environment variables: "
            + ", ".join(missing)
            + ". Create a .env file from .env.example and restart the kernel."
        )

    return Settings(
        tavily_api_key=tavily_api_key,
        llm_api_key=llm_api_key,
        llm_model=llm_model,
        llm_base_url=llm_base_url,
        tavily_max_results=max_results,
    )
