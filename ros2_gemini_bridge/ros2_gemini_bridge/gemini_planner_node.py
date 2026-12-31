"""Turn a text goal into a list of steps. Publishes nothing if the call fails."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

from .gemini import DEFAULT_MODEL, ask_json, make_client

PROMPT = ('Break this robot goal into steps. Return JSON: '
          '[{"step": 1, "action": "<verb>", "target": "<object>"}]. Goal: ')


class GeminiPlannerNode(Node):
    def __init__(self):
        super().__init__("gemini_planner_node")
        self.model = self.declare_parameter("model", DEFAULT_MODEL).value
        self.client = make_client()
        self.publisher = self.create_publisher(String, "/gemini/execution_plan", 10)
        self.create_subscription(String, "/gemini/goal_command", self.on_goal, 10)

    def on_goal(self, message):
        try:
            result = ask_json(self.client, self.model, [PROMPT + message.data])
        except Exception as error:
            self.get_logger().error(f"Query failed, publishing nothing: {error}")
            return
        self.publisher.publish(String(data=result))


def main(args=None):
    rclpy.init(args=args)
    node = GeminiPlannerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
