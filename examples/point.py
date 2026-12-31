"""Point to objects in an image."""

import json

from common import ASSETS, ask_json, draw, image, parser

args_parser = parser(__doc__)
args_parser.add_argument("--image", default=ASSETS / "shelf.png")
args_parser.add_argument("--target", default="food packages", help="what to point at")
args_parser.add_argument("--output", default="points.png")


def main(argv=None):
    args = args_parser.parse_args(argv)
    prompt = (f"Point to no more than 10 {args.target} in the image. "
              'Return JSON: [{"point": [y, x], "label": "<name>"}] with points normalized to 0-1000.')
    points = ask_json([image(args.image), prompt], args.model)
    print(json.dumps(points, indent=2))
    draw(args.image, points, args.output)


if __name__ == "__main__":
    main()
