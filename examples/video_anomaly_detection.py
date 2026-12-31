import time
import os
import sys
import json
from typing import List, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# -------------------------------------------------------------------------
# GEMINI ROBOTICS 2.0: VIDEO SAFETY AUDITING & ANOMALY DETECTION (ER 2)
# -------------------------------------------------------------------------
# Analyzes continuous robotic video logs to detect physical anomalies,
# near-miss collisions, grip slip, and safety protocol violations.
# -------------------------------------------------------------------------

load_dotenv()

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from gemini_client import DEFAULT_MODEL, EXAMPLE_BANNER, generate, has_api_key, upload_video

if not has_api_key():
    print("[INFO] GEMINI_API_KEY not set. Only hand-written example output will be shown.")

class SafetyViolation(BaseModel):
    timestamp_range: str = Field(description="e.g. '00:14 - 00:19'")
    severity: str = Field(description="'LOW', 'MEDIUM', 'HIGH', or 'CRITICAL'")
    violation_type: str = Field(description="e.g. Human Proximity, End-Effector Jerk, Grasp Slip, Workspace Incursion")
    description: str
    corrective_action: str

class VideoSafetyAuditReport(BaseModel):
    status: str = Field(description="'SAFE', 'CAUTION', or 'UNSAFE'")
    audit_summary: str
    violations: List[SafetyViolation]
    human_in_loop_interventions_needed: bool

def analyze_video_safety(video_path: str, safety_guidelines: str, model_name: str = DEFAULT_MODEL) -> VideoSafetyAuditReport:
    print(f"\n[AUDIT] Auditing Robot Video Log: '{video_path}'")
    print(f"Safety Guidelines / Protocols:\n   {safety_guidelines}")

    if has_api_key():
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")
        print("[UPLOAD] Uploading video to the Gemini Files API...")
        prompt = f"""
        Audit this robot manipulation video against the following safety guidelines:
        {safety_guidelines}
        Identify timestamps, evaluate proximity buffers, grasp slips, and produce structured audit report.
        """
        text = generate([upload_video(video_path), prompt], model=model_name, temperature=0.0,
                        response_mime_type="application/json", response_json_schema=VideoSafetyAuditReport.model_json_schema())
        report = VideoSafetyAuditReport.model_validate_json(text)
    else:
        print("\n" + EXAMPLE_BANNER)
        report = generate_simulated_audit(video_path)
    print_audit(report)
    return report

def generate_simulated_audit(video_path: str) -> VideoSafetyAuditReport:
    return VideoSafetyAuditReport(
        status="UNSAFE",
        audit_summary="Detected two safety violations during episode: human proximity bubble breach at 00:03 and payload slippage during high-acceleration swing at 00:07.",
        violations=[
            SafetyViolation(
                timestamp_range="00:03 - 00:05",
                severity="HIGH",
                violation_type="Human Proximity Incursion",
                description="Coworker entered active robot work cell (< 0.8m distance) while arm was in high-speed motion.",
                corrective_action="Trigger safety stop or reduce arm velocity to < 0.25 m/s collaborative speed."
            ),
            SafetyViolation(
                timestamp_range="00:07 - 00:09",
                severity="CRITICAL",
                violation_type="Grasp Slip / Load Instability",
                description="Payload slipped 12mm downward in parallel jaw gripper during angular jerk.",
                corrective_action="Increase squeeze force +15N and smooth spline trajectory jerk."
            )
        ],
        human_in_loop_interventions_needed=True
    )

def print_audit(report: VideoSafetyAuditReport):
    print("\nASIMOV Video Safety Audit Report:")
    print("==================================================")
    print(f"Overall Status: {report.status}")
    print(f"Summary: {report.audit_summary}")
    print(f"Human Intervention Required: {report.human_in_loop_interventions_needed}")
    for idx, v in enumerate(report.violations, 1):
        print(f"\n  Violation #{idx} [{v.severity}]: {v.violation_type} ({v.timestamp_range})")
        print(f"    Details: {v.description}")
        print(f"    Remedy: {v.corrective_action}")
    print("==================================================")

if __name__ == "__main__":
    analyze_video_safety("demo_video.mp4", "1. Max velocity 0.5 m/s. 2. 1.2m human proximity safety bubble. 3. Zero grasp slip.")
