from openai import OpenAI

from app.config import LLM
from app import db

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(base_url=LLM.base_url, api_key=LLM.api_key, timeout=LLM.timeout)
    return _client


def chat(messages, tools=None, session_id=None, round_=None):
    resp = _get_client().chat.completions.create(
        model=LLM.model,
        messages=messages,
        tools=tools,
        max_tokens=LLM.max_tokens,
        temperature=LLM.temperature,
    )
    u = resp.usage
    if session_id is not None and round_ is not None:
        db.add_usage(session_id, round_, u.prompt_tokens, u.completion_tokens, u.total_tokens)
    return resp