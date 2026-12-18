"""
Acceptance of the Terms of Service in the CLI: when the API refuses a run with the code terms_not_accepted, the CLI
shows the terms, asks the user to type yes, records the acceptance with POST /terms/accept, and runs the command again.
"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from brinkpy.utils import api_utils, terms_cli
from tests.test_result_bundle import ALL_FILES, PROBLEM, RUN_CONFIGURATION, make_bundle, make_response

API = "https://api.test"
VERSION = "2026-12-17"
REFUSAL = {
    "code": "terms_not_accepted",
    "message": "Please review and accept the Brinkpy Terms of Service before running problems.",
    "terms_version": VERSION,
    "terms_url": "https://brinkpy.app/legal/terms/",
}


def json_response(status_code: int, body) -> requests.Response:
    return make_response(status_code, json.dumps(body).encode(), "application/json")


class TermsRefusalTests(unittest.TestCase):
    def test_recognizes_the_terms_refusal(self):
        self.assertEqual(terms_cli.terms_refusal(json_response(403, {"detail": REFUSAL})), REFUSAL)

    def test_ignores_other_refusals(self):
        billing = json_response(403, {"detail": {"code": "trial_ended", "message": "Your trial ended."}})
        self.assertIsNone(terms_cli.terms_refusal(billing))
        self.assertIsNone(terms_cli.terms_refusal(json_response(400, {"detail": REFUSAL})))
        self.assertIsNone(terms_cli.terms_refusal(make_response(403, b"Forbidden", "text/plain")))


class RunAppTermsTests(unittest.TestCase):
    """run_app with paths, sign-in and validation replaced, and the API answering through a fake requests.post."""

    def setUp(self):
        root = Path(tempfile.mkdtemp())
        problems_path = root / "problems"
        problems_path.mkdir()
        self.problem_file = problems_path / "TermsTest.py"
        self.problem_file.write_text("def Problem():\n    return {}\n")
        self.run_responses = [json_response(403, {"detail": REFUSAL}), make_response(201, make_bundle(), "application/zip")]
        self.accepted = []
        self.answer = "yes"
        self.interactive = True
        patches = [
            patch.object(api_utils, "setup_paths", return_value=(API, root / "results", problems_path)),
            patch.object(api_utils, "get_token", return_value="token"),
            patch.object(api_utils, "validate_problem_module", return_value=True),
            patch.object(api_utils.console, "print"),
            patch.object(terms_cli.console, "print"),
            patch.object(terms_cli.console, "input", side_effect=lambda prompt: self.answer),
            patch.object(terms_cli.sys.stdin, "isatty", side_effect=lambda: self.interactive),
            patch.object(requests, "post", side_effect=self.fake_post),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def fake_post(self, url, **kwargs):
        if url == f"{API}/terms/accept":
            self.accepted.append(kwargs["json"]["terms_version"])
            return json_response(200, {"terms_version": VERSION, "accepted": True})
        self.assertEqual(url, f"{API}/run_app")
        return self.run_responses.pop(0)

    def run_app(self):
        return api_utils.run_app(
            RUN_CONFIGURATION, ALL_FILES, {}, {}, {}, profile_name="default", problem_file_path=self.problem_file
        )

    def test_typing_yes_records_the_acceptance_and_runs_the_command(self):
        self.assertEqual(self.run_app(), PROBLEM)
        self.assertEqual(self.accepted, [VERSION])
        self.assertEqual(self.run_responses, [])  # the run was sent again after the acceptance

    def test_anything_but_yes_runs_nothing(self):
        self.answer = "no"
        with self.assertRaises(SystemExit):
            self.run_app()
        self.assertEqual(self.accepted, [])
        self.assertEqual(len(self.run_responses), 1)  # the run wasn't sent again

    def test_without_a_terminal_it_explains_how_to_accept(self):
        self.interactive = False
        with self.assertRaises(SystemExit):
            self.run_app()
        self.assertEqual(self.accepted, [])
        printed = " ".join(str(c.args[0]) for c in terms_cli.console.print.call_args_list if c.args)
        self.assertIn("brinkpy user terms", printed)


class AcceptTermsCommandTests(unittest.TestCase):
    def setUp(self):
        patches = [
            patch.object(terms_cli, "get_api_url", return_value=API),
            patch.object(terms_cli, "get_token", return_value="token"),
            patch.object(terms_cli.console, "print"),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def test_yes_accepts_the_current_version_without_asking(self):
        with patch.object(requests, "get", return_value=json_response(200, {"terms_version": VERSION})), \
                patch.object(requests, "post", return_value=json_response(200, {"accepted": True})) as post, \
                patch.object(terms_cli.console, "input") as asked:
            self.assertTrue(terms_cli.accept_terms_command(yes=True))
        asked.assert_not_called()
        self.assertEqual(post.call_args.kwargs["json"], {"terms_version": VERSION})

    def test_nothing_to_accept_when_the_api_has_no_version(self):
        with patch.object(requests, "get", return_value=json_response(200, {"terms_version": ""})), \
                patch.object(requests, "post") as post:
            self.assertTrue(terms_cli.accept_terms_command(yes=True))
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
