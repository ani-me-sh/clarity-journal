import httpx


class InvalidOutput(Exception):
    """The model's answer didn't match the schema, even after one retry. Retrying later won't help."""


def describe_error(exc: Exception) -> str:
    """A short, safe message for the UI. Never includes journal text or model output."""
    if isinstance(exc, InvalidOutput):
        return "The model's answer didn't match the expected format."
    if isinstance(exc, TimeoutError):
        return "The model took too long to answer."
    if isinstance(exc, (ConnectionError, httpx.ConnectError)):
        return "Could not reach Ollama. Is the Ollama app running?"
    if getattr(exc, "status_code", None) == 404:
        return "Model not found in Ollama. Check the model tags in backend/.env against `ollama list`."
    return f"Analysis failed ({exc.__class__.__name__})."
