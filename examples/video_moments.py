"""Find the steps of a task in your own video, with timestamps."""

import json

from common import ask_json, parser, video

args_parser = parser(__doc__)
args_parser.add_argument("video", help="path to a video file")


def main(argv=None):
    args = args_parser.parse_args(argv)
    prompt = ('List each step of the task in this video. Return JSON: '
              '[{"start": "MM:SS", "end": "MM:SS", "action": "<description>"}].')
    print(json.dumps(ask_json([video(args.video), prompt], args.model), indent=2))


if __name__ == "__main__":
    main()
