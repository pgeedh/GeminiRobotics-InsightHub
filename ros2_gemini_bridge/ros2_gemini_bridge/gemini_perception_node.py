"""Publish 2D points for objects seen by a camera. Publishes nothing if the call fails."""

import io
import time

import rclpy
from cv_bridge import CvBridge
from google.genai import types
from PIL import Image
from rclpy.node import Node
from sensor_msgs.msg import Image as RosImage
from std_msgs.msg import String

from .gemini import DEFAULT_MODEL, ask_json, make_client

PROMPT = ('Point to the objects a robot arm could pick up. Return JSON: '
          '[{"point": [y, x], "label": "<name>"}] with points normalized to 0-1000.')


class GeminiPerceptionNode(Node):
    def __init__(self):
        super().__init__("gemini_perception_node")
        self.model = self.declare_parameter("model", DEFAULT_MODEL).value
        self.prompt = self.declare_parameter("prompt", PROMPT).value
        self.interval = self.declare_parameter("query_interval_sec", 3.0).value
        topic = self.declare_parameter("image_topic", "/camera/color/image_raw").value
        self.client = make_client()
        self.bridge = CvBridge()
        self.last_query = 0.0
        self.publisher = self.create_publisher(String, "/gemini/detections", 10)
        self.create_subscription(RosImage, topic, self.on_image, 1)

    def on_image(self, message):
        if time.monotonic() - self.last_query < self.interval:
            return
        self.last_query = time.monotonic()
        try:
            frame = self.bridge.imgmsg_to_cv2(message, desired_encoding="rgb8")
            buffer = io.BytesIO()
            Image.fromarray(frame).save(buffer, format="JPEG")
            part = types.Part.from_bytes(data=buffer.getvalue(), mime_type="image/jpeg")
            result = ask_json(self.client, self.model, [part, self.prompt])
        except Exception as error:
            self.get_logger().error(f"Query failed, publishing nothing: {error}")
            return
        self.publisher.publish(String(data=result))


def main(args=None):
    rclpy.init(args=args)
    node = GeminiPerceptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
