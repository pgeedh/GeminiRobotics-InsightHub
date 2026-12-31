"""One model call shared by both nodes."""

import os

from google import genai
from google.genai import types

DEFAULT_MODEL = "gemini-robotics-er-2-preview"


def make_client():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return genai.Client(api_key=key)


def ask_json(client, model, contents):
    """Return the model's JSON text. Errors are raised to the caller."""
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(thinking_level="medium"),
        ),
    )
    if not response.text:
        raise RuntimeError(f"{model} returned no text")
    return response.text
