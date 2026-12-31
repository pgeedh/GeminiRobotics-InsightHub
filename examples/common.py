"""Shared code for the examples: one model call, plus drawing points and boxes."""

import argparse
import functools
import json
import mimetypes
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, ImageDraw

load_dotenv()

ASSETS = Path(__file__).resolve().parent.parent / "assets"
MODEL = os.getenv("GEMINI_ROBOTICS_MODEL", "gemini-robotics-er-2-preview")


@functools.lru_cache(maxsize=1)
def client():
    # Cached: a client that is garbage-collected closes its connection mid-request.
    if not os.getenv("GEMINI_API_KEY"):
        sys.exit("Set GEMINI_API_KEY (in your shell or a .env file) to run this example.")
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--model", default=MODEL, help="model ID (default: %(default)s)")
    return p


def image(path):
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    return types.Part.from_bytes(data=Path(path).read_bytes(), mime_type=mime)


def video(path):
    """Upload a video and wait until it can be used."""
    uploaded = client().files.upload(file=path)
    while uploaded.state.name == "PROCESSING":
        time.sleep(2)
        uploaded = client().files.get(name=uploaded.name)
    if uploaded.state.name == "FAILED":
        raise RuntimeError(f"Video processing failed: {path}")
    return uploaded


def ask(contents, model=MODEL, thinking="medium", **config):
    """Return the model's text. Errors are raised, never replaced with sample data."""
    api = client()
    response = api.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level=thinking), **config
        ),
    )
    if not response.text:
        raise RuntimeError(f"{model} returned no text")
    return response.text


def ask_json(contents, model=MODEL, **config):
    return json.loads(ask(contents, model, response_mime_type="application/json", **config))


def draw(image_path, items, output):
    """Draw [y, x] points and [ymin, xmin, ymax, xmax] boxes given on a 0-1000 scale."""
    picture = Image.open(image_path).convert("RGB")
    canvas = ImageDraw.Draw(picture)
    width, height = picture.size
    for item in items:
        label = str(item.get("label", ""))
        if "box_2d" in item:
            ymin, xmin, ymax, xmax = item["box_2d"]
            x, y = xmin * width / 1000, ymin * height / 1000
            canvas.rectangle([x, y, xmax * width / 1000, ymax * height / 1000], outline="#00FF88", width=3)
        elif "point" in item:
            y, x = item["point"][0] * height / 1000, item["point"][1] * width / 1000
            canvas.ellipse([x - 6, y - 6, x + 6, y + 6], fill="#2962FF", outline="white", width=2)
        else:
            continue
        canvas.text((x + 9, max(0, y - 14)), label, fill="white", stroke_width=2, stroke_fill="black")
    picture.save(output)
    print(f"Saved {output}")
