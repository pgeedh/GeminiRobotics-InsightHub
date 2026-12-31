import os
import sys
import time
import json
from dotenv import load_dotenv

# -------------------------------------------------------------------------
# GEMINI ROBOTICS 2.0: AGENTIC TOOL USE & SEARCH GROUNDING (ER 2)
# -------------------------------------------------------------------------
# Uses Gemini Robotics ER 2's native Tool Use (Google Search Grounding &
# local API functions) to make grounded manipulation decisions.
# -------------------------------------------------------------------------

load_dotenv()

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from gemini_client import EXAMPLE_BANNER, generate, has_api_key

if not has_api_key():
    print("[INFO] GEMINI_API_KEY not set. Only hand-written example output will be shown.")

def query_local_facility_rules(material: str, location: str = "San Francisco") -> str:
    """Queries local municipality recycling facility capabilities."""
    rules = {
        "plastic_5_pp": "Recyclable in blue curbside bin. Must be rinsed clean.",
        "styrofoam_ps": "NOT accepted in standard curbside. Requires drop-off at hazardous/special waste.",
        "greasy_pizza_box": "Compostable in green organics bin. Do NOT place in blue recycling.",
        "lithium_ion_battery": "CRITICAL HAZARD: Do not place in curbside. Must be insulated and taken to e-waste."
    }
    key = material.lower().replace(" ", "_").replace("#", "")
    for k, v in rules.items():
        if k in key or key in k:
            return v
    return "Recyclable if clean rigid plastic/metal; otherwise general landfill."

def run_agentic_robot(item_description: str, location: str = "San Jose, CA"):
    print(f"\n[AGENT] Robot observing item: '{item_description}' in '{location}'...")
    
    if has_api_key():
        from google.genai import types
        prompt = f"""
        The robot arm camera observes: '{item_description}'.
        Location: '{location}'.
        Use Google Search grounding to determine:
        1. Waste stream (Compost, Recycle, Landfill, Hazardous).
        2. Handling precaution (e.g. fire hazard, puncture risk).
        3. Target bin placement location.
        """
        result = generate([prompt], temperature=0.2,
                          tools=[types.Tool(google_search=types.GoogleSearch())])
        print("\nLive Agentic Reasoning Result:")
    else:
        result = simulate_agentic_decision(item_description, location)
        print("\n" + EXAMPLE_BANNER)
    print(result)
    return result

def simulate_agentic_decision(item: str, location: str) -> str:
    rule = query_local_facility_rules(item, location)
    return f"""
    [Decision: RECYCLING STREAM DETERMINATION]
    - Item: {item}
    - Location: {location}
    - Local Rule Match: {rule}
    - Planned Action: Route to Blue Recycling Bin (Bin #2) with compliant parallel grasp.
    """

if __name__ == "__main__":
    run_agentic_robot("Plastic #5 PP cup with coffee residue")
