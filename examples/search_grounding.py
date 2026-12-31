"""Use Google Search to apply local recycling rules to what is in an image."""

from google.genai import types

from common import ASSETS, ask, image, parser

args_parser = parser(__doc__)
args_parser.add_argument("--image", default=ASSETS / "table_after.png")
args_parser.add_argument("--location", default="San Jose, CA")


def main(argv=None):
    args = args_parser.parse_args(argv)
    prompt = (f"Search for the recycling rules in {args.location}. For each piece of packaging or food "
              "waste in the image, say which bin it goes in and cite the rule.")
    print(ask([image(args.image), prompt], args.model, tools=[types.Tool(google_search=types.GoogleSearch())]))


if __name__ == "__main__":
    main()
