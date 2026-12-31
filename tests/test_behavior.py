import importlib
import json
import os
import sys
import unittest
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT_DIR)
sys.path.insert(0, os.path.join(ROOT_DIR, 'ros2_gemini_bridge'))
os.chdir(ROOT_DIR)

import gemini_client


class TestNoSilentFallback(unittest.TestCase):
    """With an API key, a failed call must raise, not return canned data."""

    CALLS = [
        ("cookbook.01_spatial_perception_recipe", lambda m: m.run_spatial_recipe()),
        ("cookbook.02_kinematic_planning_recipe", lambda m: m.run_planning_recipe()),
        ("cookbook.04_asimov_safety_guard_recipe", lambda m: m.run_safety_recipe()),
        ("cookbook.05_multi_agent_fleet_recipe", lambda m: m.run_fleet_recipe()),
        ("examples.basic_spatial_query", lambda m: m.robot_perception_query("assets/pointing_undefined.png", "point")),
        ("examples.task_decomposition", lambda m: m.plan_mission("move a box")),
        ("examples.tool_use_recycling", lambda m: m.run_agentic_robot("cup")),
        ("examples.multi_robot_coordination", lambda m: m.coordinate_robot_fleet("move a box", [])),
    ]

    def test_api_errors_propagate(self):
        client = mock.MagicMock()
        client.models.generate_content.side_effect = RuntimeError("API down")
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}), \
                mock.patch.object(gemini_client, "make_client", return_value=client):
            for name, call in self.CALLS:
                with self.subTest(name=name):
                    module = importlib.import_module(name)
                    with self.assertRaisesRegex(RuntimeError, "API down"):
                        call(module)

    def test_default_model_is_preview_id(self):
        if "GEMINI_ROBOTICS_MODEL" not in os.environ:
            self.assertEqual(gemini_client.DEFAULT_MODEL, "gemini-robotics-er-2-preview")

    def test_catalog_makes_no_verified_claim(self):
        with open("prompts/gemini_robotics_2_catalog.json", encoding="utf-8") as f:
            cards = json.load(f)["use_cases"]
        self.assertFalse([c["id"] for c in cards if c["status"] == "Verified"])


class TestRosNodesPublishNothingWithoutModelOutput(unittest.TestCase):
    def nodes(self):
        from ros2_gemini_bridge import gemini_perception_node as perception
        from ros2_gemini_bridge import gemini_planner_node as planner
        return perception, planner

    def run_nodes(self, client):
        from PIL import Image
        perception, planner = self.nodes()
        p = perception.GeminiPerceptionNode()
        p.client = client
        p.publish_detections = mock.MagicMock()
        p.process_frame(Image.new("RGB", (64, 48)))
        p.publish_detections.assert_not_called()

        n = planner.GeminiPlannerNode()
        n.client = client
        n.plan_pub = mock.MagicMock()
        with mock.patch.object(planner, "ROS2_AVAILABLE", True), \
                mock.patch.object(planner, "String", mock.MagicMock(), create=True):
            n.generate_plan("move a box")
        n.plan_pub.publish.assert_not_called()

    def test_no_key(self):
        self.run_nodes(None)

    def test_api_error(self):
        client = mock.MagicMock()
        client.models.generate_content.side_effect = RuntimeError("API down")
        self.run_nodes(client)


if __name__ == '__main__':
    unittest.main()
