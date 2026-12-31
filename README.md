# Gemini Robotics ER 2 examples

Small, runnable scripts for [Gemini Robotics ER 2](https://aistudio.google.com/docs/robotics-overview), Google DeepMind's embodied reasoning model, plus two ROS 2 nodes.

Every script calls the model. There are no canned outputs: without a working API key you get an error.

## Setup

Needs Python 3.10 or newer and a [Gemini API key](https://aistudio.google.com/apikey). The model is in preview, and API calls may be billed.

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=...
python examples/point.py
```

## Examples

| Script | What it does |
| :--- | :--- |
| [`point.py`](examples/point.py) | Points to objects and draws the points |
| [`detect_boxes.py`](examples/detect_boxes.py) | Draws 2D boxes around objects |
| [`check_success.py`](examples/check_success.py) | Compares before and after images to judge a task |
| [`plan_task.py`](examples/plan_task.py) | Breaks a goal into steps tied to points in the image |
| [`video_moments.py`](examples/video_moments.py) | Timestamps the steps in your own video |
| [`search_grounding.py`](examples/search_grounding.py) | Uses Google Search to sort waste by local rules |

Each takes `--help`. Set `GEMINI_ROBOTICS_MODEL` or pass `--model` to use another model.

## ROS 2

See [`ros2_gemini_bridge`](ros2_gemini_bridge).

## Tests

```bash
python -m unittest discover -s tests
```

The tests replace the API with a stub, so they check the code, not the quality of the model's answers.

## Sources and licence

Code is [MIT](LICENSE). The images in `assets/` come from Google DeepMind's public robotics material and are not covered by that licence. For benchmarks, see [DeepMind's model page](https://deepmind.google/models/gemini-robotics/embodied-reasoning/).
