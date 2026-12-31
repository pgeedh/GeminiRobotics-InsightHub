"""Detect objects and draw 2D boxes around them."""

import json

from common import ASSETS, ask_json, draw, image, parser

args_parser = parser(__doc__)
args_parser.add_argument("--image", default=ASSETS / "table_before.png")
args_parser.add_argument("--output", default="boxes.png")

PROMPT = ("Detect the objects a robot arm could pick up. Return JSON: "
          '[{"box_2d": [ymin, xmin, ymax, xmax], "label": "<name>"}] normalized to 0-1000.')


def main(argv=None):
    args = args_parser.parse_args(argv)
    boxes = ask_json([image(args.image), PROMPT], args.model)
    print(json.dumps(boxes, indent=2))
    draw(args.image, boxes, args.output)


if __name__ == "__main__":
    main()
