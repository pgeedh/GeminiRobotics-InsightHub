import contextlib
import importlib
import io
import os
import sys
import tempfile
import types as pytypes
import unittest
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path[:0] = [os.path.join(ROOT, "examples"), os.path.join(ROOT, "ros2_gemini_bridge")]

import common

REPLY = '[{"point": [500, 500], "box_2d": [100, 100, 200, 200], "label": "thing"}]'


def stub_client(text=REPLY, error=None):
    client = mock.MagicMock()
    client.models.generate_content.return_value.text = text
    client.models.generate_content.side_effect = error
    client.files.upload.return_value.state.name = "ACTIVE"
    client.files.upload.return_value = pytypes.SimpleNamespace(
        state=pytypes.SimpleNamespace(name="ACTIVE"), name="f", uri="u", mime_type="video/mp4")
    return client


class TestExamples(unittest.TestCase):
    SCRIPTS = ["point", "detect_boxes", "check_success", "plan_task", "video_moments", "search_grounding"]

    def run_script(self, name, client):
        module = importlib.import_module(name)
        with tempfile.TemporaryDirectory() as folder:
            args = ["clip.mp4"] if name == "video_moments" else []
            if name in ("point", "detect_boxes", "plan_task"):
                args = ["--output", os.path.join(folder, "out.png")]
            with mock.patch.object(common, "client", return_value=client), \
                    contextlib.redirect_stdout(io.StringIO()):
                module.main(args)
        return client.models.generate_content.call_args.kwargs

    def test_every_script_calls_the_model(self):
        for name in self.SCRIPTS:
            with self.subTest(name):
                call = self.run_script(name, stub_client())
                self.assertEqual(call["model"], common.MODEL)
                self.assertEqual(call["config"].thinking_config.thinking_level.value.lower(), "medium")

    def test_api_errors_are_not_hidden(self):
        for name in self.SCRIPTS:
            with self.subTest(name), self.assertRaisesRegex(RuntimeError, "API down"):
                self.run_script(name, stub_client(error=RuntimeError("API down")))


class TestRosNodes(unittest.TestCase):
    def setUp(self):
        class Node:
            def __init__(self, name):
                self.publisher_mock, self.logger = mock.MagicMock(), mock.MagicMock()

            def declare_parameter(self, name, default):
                return pytypes.SimpleNamespace(value=default)

            def create_publisher(self, *args):
                return self.publisher_mock

            def create_subscription(self, *args):
                pass

            def get_logger(self):
                return self.logger

        class String:
            def __init__(self, data=""):
                self.data = data

        stubs = {name: mock.MagicMock() for name in
                 ["rclpy", "cv_bridge", "sensor_msgs", "sensor_msgs.msg", "std_msgs"]}
        stubs["rclpy.node"] = pytypes.SimpleNamespace(Node=Node)
        stubs["std_msgs.msg"] = pytypes.SimpleNamespace(String=String)
        patcher = mock.patch.dict(sys.modules, stubs)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.String = String

    def run_node(self, module_name, class_name, client):
        module = importlib.import_module(f"ros2_gemini_bridge.{module_name}")
        with mock.patch.object(module, "make_client", return_value=client):
            node = getattr(module, class_name)()
        if module_name == "gemini_perception_node":
            import numpy
            node.bridge.imgmsg_to_cv2.return_value = numpy.zeros((8, 8, 3), dtype=numpy.uint8)
            node.on_image(object())
        else:
            node.on_goal(self.String("move the cup"))
        return node.publisher_mock

    def test_publishes_only_model_output(self):
        for module, name in [("gemini_perception_node", "GeminiPerceptionNode"),
                             ("gemini_planner_node", "GeminiPlannerNode")]:
            with self.subTest(module):
                publisher = self.run_node(module, name, stub_client())
                self.assertEqual(publisher.publish.call_args.args[0].data, REPLY)
                publisher = self.run_node(module, name, stub_client(error=RuntimeError("down")))
                publisher.publish.assert_not_called()


if __name__ == "__main__":
    unittest.main()
