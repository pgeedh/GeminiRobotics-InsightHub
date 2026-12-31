"""
Gemini Robotics 2.0 Cookbook: Recipe 3 - Continuous Video Slip & Anomaly Tracking
Ingest continuous robot camera streams, detect payload slips, and generate real-time controller trims.

Usage:
  python cookbook/03_continuous_video_slip_recipe.py [--video path/to/robot_run.mp4]
"""

import os
import sys
import json
import argparse

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from gemini_client import DEFAULT_MODEL, EXAMPLE_BANNER, generate, has_api_key, upload_video

def run_video_recipe(video_path: str = "robot_incident_log.mp4", model_name: str = DEFAULT_MODEL):
    print("=" * 60)
    print("Recipe 3: Video Slip & Anomaly Tracking")
    print(f"Target Model: {model_name}")
    print(f"Input Video:  {video_path}")
    print("=" * 60)

    prompt = """
    Analyze the continuous robot manipulation video feed.
    Track gripper-payload contact kinematics across frames.
    Return a structured JSON report:
    {
      "episode_duration_sec": <float>,
      "anomalies_detected": [
        {
          "timestamp_sec": <float>,
          "event_type": "SLIP|CONTACT_LOSS|COLLISION_RISK",
          "displacement_mm": <float>,
          "closed_loop_recovery_action": {
            "delta_squeeze_force_n": <float>,
            "pause_trajectory_ms": <int>,
            "relevel_pitch_deg": <float>
          }
        }
      ],
      "task_outcome": "SUCCESS|FAILURE_RECOVERED|UNRECOVERABLE"
    }
    """

    if has_api_key():
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}. Pass one with --video.")
        text = generate([upload_video(video_path), prompt], model=model_name)
        print("\n[LIVE VIDEO ANALYSIS]")
        print(text)
        return text

    sim_report = {
        "episode_duration_sec": 12.4,
        "anomalies_detected": [
            {
                "timestamp_sec": 3.45,
                "event_type": "SLIP",
                "displacement_mm": 14.2,
                "closed_loop_recovery_action": {
                    "delta_squeeze_force_n": 12.5,
                    "pause_trajectory_ms": 250,
                    "relevel_pitch_deg": -3.2
                }
            }
        ],
        "task_outcome": "FAILURE_RECOVERED"
    }
    print("\n" + EXAMPLE_BANNER)
    print(json.dumps(sim_report, indent=2))
    return json.dumps(sim_report)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Recipe 3: Video Slip & Anomaly Tracking")
    parser.add_argument("--video", default="robot_incident_log.mp4", help="Path to video file")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Model ID")
    args = parser.parse_args()
    run_video_recipe(args.video, args.model)
