import asyncio

from langchain_core.exceptions import OutputParserException
from langchain_ollama import ChatOllama
from pydantic import ValidationError

from app.config import settings
from app.llm.errors import InvalidOutput
from app.llm.prompts import extract_messages
from app.llm.schemas import Extraction, clean_extraction


def _extractor():
    chat = ChatOllama(
        model=settings.llm_extract_model,
        base_url=settings.ollama_base_url,
        temperature=0,  # extraction should be repeatable, not creative
        num_ctx=8192,  # room for the prompt + a long entry
    )
    # Sends Extraction's JSON schema to Ollama, which constrains the output to it,
    # then parses the answer back into an Extraction object.
    return chat.with_structured_output(Extraction)


async def _ask(messages) -> Extraction:
    return await asyncio.wait_for(_extractor().ainvoke(messages), timeout=settings.llm_timeout_seconds)


async def extract(text: str, habits: list[dict]) -> dict:
    messages = extract_messages(text, habits)
    try:
        result = await _ask(messages)
    except (ValidationError, OutputParserException):
        try:
            result = await _ask(messages)  # one retry: small models sometimes slip once
        except (ValidationError, OutputParserException):
            raise InvalidOutput("model returned invalid structured output") from None
    return clean_extraction(result, habits)
