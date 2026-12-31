"""
Gemini Robotics 2.0 Cookbook: Interactive Testing Sandbox
Allows developers to immediately test custom prompts with custom images and models.

Usage:
  python cookbook/interactive_sandbox.py
"""

import os
import sys
import json
from PIL import Image, ImageDraw
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

load_dotenv()
from gemini_client import DEFAULT_MODEL, EXAMPLE_BANNER, generate, has_api_key, image_part

def interactive_test_loop():
    print("=" * 60)
    print("Gemini Robotics 2.0 Interactive Testing Sandbox")
    print("=" * 60)
    print("Feed any image and test prompt to evaluate spatial grounding & planning.")
    print("API Key Status:", "Configured" if has_api_key() else "Not set (only a hand-written example is shown)")
    print("=" * 60)

    model_id = input(f"\nEnter Model ID [default: {DEFAULT_MODEL}]: ").strip() or DEFAULT_MODEL
    img_path = input("Enter path to test image [default: assets/pointing_undefined.png]: ").strip() or "assets/pointing_undefined.png"

    if not os.path.exists(img_path):
        print(f"[ERROR] Image not found: {img_path}")
        return

    default_prompt = "Point to all manipulable tools and return JSON: [{\"point\": [y, x], \"label\": \"<name>\"}] with coordinates in 0-1000."
    print(f"\nDefault Prompt: {default_prompt}")
    user_prompt = input("Enter prompt (or press Enter to use default): ").strip() or default_prompt

    print(f"\n[EXECUTING TEST QUERY with {model_id}]...")
    
    if has_api_key():
        print("\n[RESPONSE]")
        print(generate([image_part(img_path), user_prompt], model=model_id, temperature=0.2))
        return

    mock_result = [
        {"point": [410, 320], "label": "test_object_alpha"},
        {"point": [680, 540], "label": "test_object_bravo"}
    ]
    print("\n" + EXAMPLE_BANNER)
    print(json.dumps(mock_result, indent=2))

if __name__ == "__main__":
    interactive_test_loop()
