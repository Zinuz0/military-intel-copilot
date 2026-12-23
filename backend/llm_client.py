"""
llm_client.py
-------------
Shared async Gemini LLM helper using the official google-genai SDK.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


def get_api_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if not key or key.startswith("your_"):
        return None
    return key


def get_llm_model() -> str:
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def has_llm_key() -> bool:
    return get_api_key() is not None


async def chat_completion(
    system_prompt: str,
    user_message: str,
    temperature: float = 0.1,
    json_mode: bool = False,
) -> str:
    """Call Gemini asynchronously via google-genai and return the text response."""
    api_key = get_api_key()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in .env.")

    client = genai.Client(api_key=api_key)
    config_kwargs: dict = {
        "system_instruction": system_prompt,
        "temperature": temperature,
    }
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    response = await client.aio.models.generate_content(
        model=get_llm_model(),
        contents=user_message,
        config=types.GenerateContentConfig(**config_kwargs),
    )
    return response.text or ""
