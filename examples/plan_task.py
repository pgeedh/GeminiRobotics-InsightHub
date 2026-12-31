"""Break a goal into steps, grounded in what the camera sees."""

import json

from common import ASSETS, ask_json, draw, image, parser

args_parser = parser(__doc__)
args_parser.add_argument("--image", default=ASSETS / "table_before.png")
args_parser.add_argument("--goal", default="put the bread next to the bowl")
args_parser.add_argument("--output", default="plan.png")


def main(argv=None):
    args = args_parser.parse_args(argv)
    prompt = (f"You plan for a robot arm. Goal: {args.goal!r}. Use only objects visible in the image. "
              'Return JSON: [{"step": 1, "action": "<verb phrase>", "point": [y, x], "label": "<step and object>"}] '
              "with points normalized to 0-1000.")
    steps = ask_json([image(args.image), prompt], args.model)
    print(json.dumps(steps, indent=2))
    draw(args.image, steps, args.output)


if __name__ == "__main__":
    main()
