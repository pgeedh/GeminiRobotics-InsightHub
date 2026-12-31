# Gemini Robotics ER 2 examples

Small, runnable scripts for [Gemini Robotics ER 2](https://aistudio.google.com/docs/robotics-overview), Google DeepMind's embodied reasoning model, plus two ROS 2 nodes.

Every script calls the model. There are no canned outputs: without a working API key you get an error.

<p align="center">
  <img src="assets/humanoid.gif" width="49%" alt="Humanoid robot working at a shelf">
  <img src="assets/multi_robot.gif" width="49%" alt="Two robots working together">
</p>
<p align="center"><sub>Google DeepMind demo footage, not produced by this repository.</sub></p>

## Examples

The annotated pictures below are Google DeepMind's published figures, showing the kind of result each task is about. Your run will differ.

### Pointing

<img src="assets/deepmind_pointing.png" width="600" alt="Points labelling objects on a table between two robot arms">

```bash
python examples/point.py --image your_scene.jpg --target "objects"
```

### Trajectory and task planning

<img src="assets/deepmind_trajectory.png" width="600" alt="Numbered waypoints for a robot arm brushing crumbs">

```bash
python examples/plan_task.py --image your_scene.jpg --goal "brush the crumbs into a pile"
```

### Did the robot succeed?

| Before | After |
| :---: | :---: |
| <img src="assets/table_before.png" width="400" alt="Two robot arms over a table before the task"> | <img src="assets/table_after.png" width="400" alt="The same table after the task"> |

```bash
python examples/check_success.py
```

### Object detection

<img src="assets/shelf.png" width="600" alt="A robot's view of a store shelf and shopping cart">

```bash
python examples/detect_boxes.py --image assets/shelf.png
```

### More

| Script | What it does |
| :--- | :--- |
| [`video_moments.py`](examples/video_moments.py) | Timestamps the steps in your own video |
| [`search_grounding.py`](examples/search_grounding.py) | Uses Google Search to sort waste by local rules |

## Setup

Needs Python 3.10 or newer and a [Gemini API key](https://aistudio.google.com/apikey). The model is in preview, and API calls may be billed.

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...
python examples/check_success.py
```

Each takes `--help`. Set `GEMINI_ROBOTICS_MODEL` or pass `--model` to use another model.

## ROS 2

See [`ros2_gemini_bridge`](ros2_gemini_bridge).

## Tests

```bash
python -m unittest discover -s tests
```

The tests replace the API with a stub, so they check the code, not the quality of the model's answers.

## Sources and licence

Code is [MIT](LICENSE). The images and clips in `assets/` come from Google DeepMind's public robotics material and are not covered by that licence. For benchmarks, see [DeepMind's model page](https://deepmind.google/models/gemini-robotics/embodied-reasoning/).
