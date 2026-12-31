"""Compare before and after images to judge whether a task was completed."""

import json

from common import ASSETS, ask_json, image, parser

args_parser = parser(__doc__)
args_parser.add_argument("--before", default=ASSETS / "table_before.png")
args_parser.add_argument("--after", default=ASSETS / "table_after.png")
args_parser.add_argument("--task", default="clear the food items off the table")


def main(argv=None):
    args = args_parser.parse_args(argv)
    prompt = (f"The first image was taken before a robot attempted this task, the second after: {args.task!r}. "
              'Return JSON: {"success": true|false, "changes": ["<what changed>"], "reason": "<why>"}.')
    result = ask_json([image(args.before), image(args.after), prompt], args.model)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
