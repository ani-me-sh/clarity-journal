"""Which model answers which role, plus the two ways we call a model: structured and plain text.
Every call has a timeout. Structured output is validated, with one retry."""
import asyncio
import re

from langchain_core.exceptions import OutputParserException
from langchain_ollama import ChatOllama
from pydantic import BaseModel, ValidationError

from app.config import settings
from app.llm.errors import InvalidOutput

# Roles are config, not code: point two roles at the same tag to avoid model swaps.
ROLE_SETTINGS = {"extractor": "llm_extract_model", "coach": "llm_coach_model"}


def pick_provider(user: dict) -> str:
    return "local"


def model_for(role: str) -> str:
    return getattr(settings, ROLE_SETTINGS[role])


def _chat(role: str):
    return ChatOllama(
        model=model_for(role),
        base_url=settings.ollama_base_url,
        temperature=0 if role == "extractor" else 0.4,  # extraction repeatable, coaching a bit warmer
        num_ctx=8192,
    )


async def _timed(awaitable):
    return await asyncio.wait_for(awaitable, timeout=settings.llm_timeout_seconds)


async def call_structured(role: str, messages, schema: type[BaseModel], provider: str) -> tuple[BaseModel, dict]:
    runnable = _chat(role).with_structured_output(schema)
    try:
        result = await _timed(runnable.ainvoke(messages))
    except (ValidationError, OutputParserException):
        try:
            result = await _timed(runnable.ainvoke(messages))  # one retry: small models sometimes slip once
        except (ValidationError, OutputParserException):
            raise InvalidOutput("model returned invalid structured output") from None
    return result, {"provider": "local", "model": model_for(role)}


async def call_text(role: str, messages, provider: str) -> tuple[str, dict]:
    response = await _timed(_chat(role).ainvoke(messages))
    # Some local "thinking" models put their reasoning in <think> tags; keep only the answer.
    text = re.sub(r"<think>.*?</think>", "", response.text, flags=re.DOTALL).strip()
    return text, {"provider": "local", "model": model_for(role)}
