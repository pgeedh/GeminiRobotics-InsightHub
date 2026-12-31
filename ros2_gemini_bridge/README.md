# ros2_gemini_bridge

Experimental ROS 2 nodes for Gemini Robotics ER 2. They have been tested with stubbed ROS modules, not on a live ROS 2 system or a robot.

| Node | Subscribes | Publishes |
| :--- | :--- | :--- |
| `gemini_perception_node` | `/camera/color/image_raw` | `/gemini/detections` (JSON points, `[y, x]` on 0-1000) |
| `gemini_planner_node` | `/gemini/goal_command` | `/gemini/execution_plan` (JSON steps) |

Both publish `std_msgs/String`, and publish nothing when a call fails. The output is model text: validate it before anything moves.

Put this folder in your workspace's `src/`, then:

```bash
pip install "google-genai>=1.55" pillow
export GEMINI_API_KEY=...
colcon build --packages-select ros2_gemini_bridge
source install/setup.bash
ros2 run ros2_gemini_bridge gemini_perception_node
```

Parameters: `model` (both), and `prompt`, `image_topic`, `query_interval_sec` (perception).
