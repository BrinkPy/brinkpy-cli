"""
Acceptance of the Terms of Service. The API refuses runs with the code terms_not_accepted until the user accepts the
current version of the terms: the CLI then shows the link, asks the user to type yes, sends the acceptance, and runs
the command. 'brinkpy user terms' does the same without a run, for example before using Brinkpy from a script.
"""

import sys

import requests
from rich.console import Console

from brinkpy.utils.api_utils import get_api_url
from brinkpy.utils.auth_cli import get_token
from brinkpy.utils.icons import ICON_ASK, ICON_ERR, ICON_INFO, ICON_OK, ICON_WARN
from brinkpy.utils.terminal import typed_answers_possible

console = Console()

TERMS_CODE = "terms_not_accepted"
TERMS_URL = "https://brinkpy.app/legal/terms/"


def terms_refusal(response: requests.Response) -> dict | None:
    """The refusal's details when the API refused a run because the terms weren't accepted, otherwise None."""
    if response.status_code != 403:
        return None
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):
        return None
    if isinstance(detail, dict) and detail.get("code") == TERMS_CODE:
        return detail
    return None


def show_terms(terms_url: str) -> None:
    console.print(f"{ICON_INFO} Please review the Brinkpy Terms of Service before using Brinkpy: {terms_url}")
    console.print(
        f"{ICON_INFO} In short: your problems and results are yours, we don't keep copies of them, "
        "we don't train AI on them, and we never sell them."
    )


def ask_to_accept() -> bool:
    """
    Ask the user to type yes. Without a terminal to type in, or in a notebook cell that can't pass a typed answer,
    explain how to accept and return False.
    """
    if not sys.stdin.isatty() or not typed_answers_possible():
        console.print(
            f"{ICON_WARN} Review the terms at the link above, then accept them by running: brinkpy user terms --yes"
        )
        return False
    answer = console.input(f"{ICON_ASK} Type yes to accept the Terms of Service: ").strip().lower()
    if answer != "yes":
        console.print(f"{ICON_INFO} The terms were not accepted, so nothing was run. You can accept them later.")
        return False
    return True


def send_acceptance(api_url: str, access_token: str, terms_version: str) -> bool:
    """Record the acceptance with the API. Returns True when it was recorded."""
    try:
        response = requests.post(
            f"{api_url.rstrip('/')}/terms/accept",
            json={"terms_version": terms_version},
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=30,
        )
    except requests.RequestException as e:
        console.print(f"{ICON_ERR} Could not reach the Brinkpy API to record your acceptance: {e}", style="red")
        return False
    if response.ok:
        console.print(f"{ICON_OK} Thank you. You accepted the Terms of Service (version {terms_version}).\n")
        return True
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):
        detail = response.text
    message = detail.get("message") if isinstance(detail, dict) else detail
    console.print(f"{ICON_ERR} Your acceptance could not be recorded: {message}", style="red")
    return False


def accept_terms_for_run(refusal: dict, api_url: str, access_token: str) -> bool:
    """For a run refused because the terms weren't accepted: show them, ask, and record the acceptance."""
    show_terms(refusal.get("terms_url") or TERMS_URL)
    if not ask_to_accept():
        return False
    return send_acceptance(api_url, access_token, refusal.get("terms_version", ""))


def accept_terms_command(yes: bool = False) -> bool:
    """'brinkpy user terms': show the current terms and record the acceptance. --yes accepts without asking."""
    api_url = get_api_url()
    try:
        response = requests.get(f"{api_url.rstrip('/')}/terms", timeout=30)
        response.raise_for_status()
        info = response.json()
    except (requests.RequestException, ValueError) as e:
        console.print(f"{ICON_ERR} Could not reach the Brinkpy API: {e}", style="red")
        return False
    terms_version = info.get("terms_version", "")
    terms_url = info.get("terms_url") or TERMS_URL
    if not terms_version:
        console.print(f"{ICON_INFO} Brinkpy doesn't ask you to accept the Terms of Service right now: {terms_url}")
        return True
    show_terms(terms_url)
    if not yes and not ask_to_accept():
        return False
    access_token = get_token()
    if not access_token:
        console.print(f"{ICON_ERR} You are not signed in. Run 'brinkpy user auth' and try again.", style="red")
        return False
    return send_acceptance(api_url, access_token, terms_version)
