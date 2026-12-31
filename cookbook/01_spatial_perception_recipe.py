"""
Gemini Robotics 2.0 Cookbook: Recipe 1 - Spatial Perception & 6DoF Grasping
Test 2D/3D spatial grounding, point detection, and 6DoF grasp affordances with any image.

Usage:
  python cookbook/01_spatial_perception_recipe.py [--image path/to/image.png] [--model gemini-robotics-er-2-preview]
"""

import os
import sys
import json
import argparse

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None
    ImageDraw = None

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from gemini_client import DEFAULT_MODEL, EXAMPLE_BANNER, generate, has_api_key, image_part

def run_spatial_recipe(image_path: str = "assets/pointing_undefined.png", model_name: str = DEFAULT_MODEL):
    print("=" * 60)
    print("Recipe 1: Spatial Perception & 6DoF Grasping")
    print(f"Target Model: {model_name}")
    print(f"Input Image:  {image_path}")
    print("=" * 60)

    prompt = """
    Analyze the physical scene and detect all manipulable items.
    For each item, return a JSON array formatted as:
    [
      {
        "label": "<name>",
        "box_2d": [ymin, xmin, ymax, xmax],
        "box_3d": {
          "center": [x, y, z],
          "size": [dx, dy, dz],
          "rotation_rpy": [roll, pitch, yaw]
        },
        "grasp_affordance": {
          "target_point_2d": [y, x],
          "approach_vector": [vx, vy, vz],
          "gripper_aperture_mm": 50,
          "grasp_type": "pinch|power|suction"
        }
      }
    ]
    All 2D coordinates normalized to 0-1000. 3D coordinates in camera frame meters.
    """

    if has_api_key():
        text = generate([image_part(image_path), prompt], model=model_name, temperature=0.2)
        print("\n[LIVE RESPONSE]")
        print(text)
        return text

    sim_output = [
        {
            "label": "calibration_wrench",
            "box_2d": [420, 280, 650, 450],
            "box_3d": {
                "center": [-0.12, 0.52, -0.05],
                "size": [0.05, 0.22, 0.03],
                "rotation_rpy": [0.0, 0.0, -30.0]
            },
            "grasp_affordance": {
                "target_point_2d": [535, 365],
                "approach_vector": [0.0, 0.0, -1.0],
                "gripper_aperture_mm": 32,
                "grasp_type": "pinch"
            }
        },
        {
            "label": "industrial_connector",
            "box_2d": [610, 520, 780, 710],
            "box_3d": {
                "center": [0.15, 0.60, -0.08],
                "size": [0.12, 0.14, 0.10],
                "rotation_rpy": [0.0, 0.0, 10.0]
            },
            "grasp_affordance": {
                "target_point_2d": [695, 615],
                "approach_vector": [0.0, 0.0, -1.0],
                "gripper_aperture_mm": 60,
                "grasp_type": "power"
            }
        }
    ]
    print("\n" + EXAMPLE_BANNER)
    print(json.dumps(sim_output, indent=2))
    return json.dumps(sim_output)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Recipe 1: Spatial Perception")
    parser.add_argument("--image", default="assets/pointing_undefined.png", help="Path to input image")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Model ID")
    args = parser.parse_args()
    run_spatial_recipe(args.image, args.model)
