"""
Record what a brinkpy command prints and save it as an SVG image for the docs.

The image shows the terminal output exactly as a user sees it: colors, table lines, and emoji, in a terminal
window. Rich draws the SVG, positioning every character itself, so the tables line up in any browser.

Usage, from the project root (the folder with problems/):

    python scripts/terminal_svg.py OUTPUT.svg analyze default -s -r
        Only the opening lines: the profile notice, the command and profile line, any warnings, and the options
        table. Nothing is sent to the API.

    python scripts/terminal_svg.py --run-with problems/BeamPlasticMoment.py OUTPUT.svg analyze
        A full run against the API with that problem file. The file picker is replaced by the file given, so the
        image still shows the "Please select a problem file" line a user sees. The run's results are saved in
        results/ as usual. Set BRINKPY_API_URL to choose the API.

    python scripts/terminal_svg.py --run-with problems/BeamPlasticMoment.py --rate-limited OUTPUT.svg analyze
        The same, but the run is refused by the per-user minute limit, as the API refuses it: the API's answer to
        /run_app is replaced by the 429 response it sends, so no run starts and none of the quota is used. Signing
        in still uses Auth0. Update RATE_LIMIT_RESPONSE when the API changes its message.

Regenerate the images in docs/cli/images/ when the CLI's output changes.
"""

import argparse
import contextlib
import sys
from pathlib import Path

from rich.console import Console

import brinkpy.brinkpy as cli
from brinkpy.utils import api_utils, auth_cli, profile_management, terminal, utilities
from brinkpy.utils.icons import ICON_INFO

TERMINAL_WIDTH = 100

# The 429 response the API sends when a user starts a 21st run within a minute (api/fastapi_app.py,
# enhanced_rate_limit_handler, with the default limits)
RATE_LIMIT_RESPONSE = {
    "error": "Rate limit exceeded",
    "endpoint": "/run_app",
    "limit_exceeded": "20 requests per minute per user",
    "limit_type": "per_minute",
    "all_limits": (
        "20 requests per minute per user, 500 requests per day per user, "
        "240 requests per minute per network address, 5000 requests per day per network address"
    ),
    "reason": "This endpoint performs intensive computations",
    "suggestion": "Wait a minute, then try again",
    "retry_after_seconds": 60,
}


def rate_limited_post(original_post):
    """requests.post, except that /run_app gets the API's 429 rate limit response."""
    import json

    import requests

    def post(url, *args, **kwargs):
        if not str(url).rstrip("/").endswith("/run_app"):
            return original_post(url, *args, **kwargs)
        response = requests.Response()
        response.status_code = 429
        response._content = json.dumps(RATE_LIMIT_RESPONSE).encode()
        response.headers["Content-Type"] = "application/json"
        response.headers["Retry-After"] = "60"
        response.url = str(url)
        return response

    return post


def main() -> None:
    parser = argparse.ArgumentParser(description="Save the terminal output of a brinkpy command as an SVG.")
    # --run-with goes before OUTPUT: everything after OUTPUT is the brinkpy command
    parser.add_argument("--run-with", type=Path, help="Run the command against the API with this problem file")
    parser.add_argument(
        "--rate-limited", action="store_true", help="With --run-with: show the run refused by the minute limit"
    )
    parser.add_argument("output", type=Path, help="SVG file to write")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="The brinkpy command and its options")
    options = parser.parse_args()
    if not options.command:
        parser.error("Give the brinkpy command to record, for example: analyze default -s")
    if options.rate_limited and options.run_with is None:
        parser.error("--rate-limited needs --run-with")

    # One recording console in place of the console of each CLI module
    console = Console(record=True, width=TERMINAL_WIDTH, force_terminal=True, color_system="truecolor")
    for module in (cli, api_utils, auth_cli, profile_management, terminal, utilities):
        module.console = console
    # A spinner redraws itself in place and disappears when its task ends, but a recording keeps every frame on
    # one line. Leave it out, so the image shows the terminal as it looks when the command finishes.
    console.status = lambda *args, **kwargs: contextlib.nullcontext()

    if options.run_with is None:
        cli.run_app = lambda *args, **kwargs: None  # Stop before the API
    else:
        problem_file = options.run_with.resolve()
        if not problem_file.is_file():
            parser.error(f"Problem file not found: {problem_file}")
        def choose_problem_file(problems_path):
            # In place of the file picker, with the line it prints before the dialog opens
            console.print(f"{ICON_INFO} Please select a problem file from the popup menu")
            return problem_file

        api_utils.get_problem_file_name = choose_problem_file
        if options.rate_limited:
            api_utils.requests.post = rate_limited_post(api_utils.requests.post)

    command_line = "brinkpy " + " ".join(options.command)
    console.print(f"[bold green]$[/] {command_line}")
    try:
        cli.app(options.command, standalone_mode=False)
    except SystemExit:
        pass

    options.output.parent.mkdir(parents=True, exist_ok=True)
    console.save_svg(str(options.output), title=command_line)
    print(f"Saved {options.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
