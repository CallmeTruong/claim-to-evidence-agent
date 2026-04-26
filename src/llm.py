from __future__ import annotations

import json
import re

from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from .config import Settings


def build_llm(settings: Settings) -> ChatOpenAI:
    """Create the chat model used by graph nodes."""
    kwargs = {}
    if settings.llm_base_url:
        kwargs["base_url"] = settings.llm_base_url

    return ChatOpenAI(
        model=settings.llm_model,
        temperature=0,
        api_key=settings.llm_api_key,
        **kwargs,
    )


def _extract_json(text: str) -> dict:
    """Extract a JSON object from a model response."""
    text = text.strip()

    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    elif not text.startswith("{"):
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError(f"Model did not return JSON: {text[:300]}")
        text = text[start : end + 1]

    return json.loads(text)


def structured_call(llm: ChatOpenAI, schema: type[BaseModel], messages):
    """Run an LLM call and return a Pydantic object matching the schema.

    OpenAI supports LangChain's native structured output well. Some
    OpenAI-compatible providers, including certain DeepSeek/Gemini endpoints,
    may reject that response_format. In that case, fall back to plain JSON.
    """
    try:
        return llm.with_structured_output(schema).invoke(messages)
    except Exception as native_error:
        json_schema = json.dumps(schema.model_json_schema(), ensure_ascii=False)
        fallback_messages = list(messages) + [
            (
                "human",
                "Return ONLY one valid JSON object that matches this JSON Schema. "
                "Do not include markdown fences or explanation.\n\n"
                f"JSON Schema:\n{json_schema}",
            )
        ]

        response = llm.invoke(fallback_messages)
        try:
            data = _extract_json(response.content)
            return schema.model_validate(data)
        except Exception as fallback_error:
            raise RuntimeError(
                "Native structured output failed, and JSON fallback also failed."
            ) from fallback_error
