"""Shared Gemini API call for the CLI, examples and cookbook recipes.

Rule: with an API key, you get the model's answer or an error. Canned data is
only shown when no key is set, and it is always labelled as an example.
"""

import functools
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DEFAULT_MODEL = os.getenv("GEMINI_ROBOTICS_MODEL", "gemini-robotics-er-2-preview")

EXAMPLE_BANNER = "[EXAMPLE OUTPUT - hand-written, NOT from a model. Set GEMINI_API_KEY for a live call.]"


def has_api_key() -> bool:
    key = os.getenv("GEMINI_API_KEY", "")
    return bool(key) and "your_api_key" not in key


@functools.lru_cache(maxsize=1)
def make_client():
    # Cached: a client that is garbage-collected closes its connection mid-request.
    from google import genai
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def generate(contents, model: str = DEFAULT_MODEL, thinking_level: str = "medium", **config) -> str:
    """Call the model and return its text. API errors are raised, never hidden."""
    from google.genai import types
    client = make_client()
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
            **config,
        ),
    )
    if not response.text:
        raise RuntimeError(f"{model} returned no text")
    return response.text


def upload_video(path: str):
    """Upload a video and wait until the Files API has processed it."""
    import time
    client = make_client()
    video = client.files.upload(file=path)
    while video.state.name == "PROCESSING":
        time.sleep(2)
        video = client.files.get(name=video.name)
    if video.state.name == "FAILED":
        raise RuntimeError(f"Video processing failed: {path}")
    return video


def image_part(path: str):
    """Load an image file as a request part with the right MIME type."""
    import mimetypes
    from google.genai import types
    with open(path, "rb") as f:
        data = f.read()
    return types.Part.from_bytes(data=data, mime_type=mimetypes.guess_type(path)[0] or "image/jpeg")
