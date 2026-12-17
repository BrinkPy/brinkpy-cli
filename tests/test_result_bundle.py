"""
The API returns a run's results in one response: a zip with problem.json and the xlsx, pdf and pickle files. These
tests check that the CLI asks for the zip, saves what it holds, and stops with a clear message when the response
isn't a zip (an API version that doesn't send one) or when the API refuses an outdated CLI (426).
"""

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import requests

from brinkpy.utils import api_utils

REQUEST_ID = "0123456789abcdef0123456789abcdef"
PROBLEM = {"Request_ID": REQUEST_ID, "name": "Bundle Test", "Info": []}
ALL_FILES = {"save_excel_summary": True, "save_plots_to_pdf": True, "save_plots_to_pickle": True}
RUN_CONFIGURATION = {"run_type": "analyze"}


def make_bundle(members=("xlsx", "pdf", "pickle"), problem=PROBLEM) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        bundle.writestr("problem.json", json.dumps(problem))
        for file_type in members:
            bundle.writestr(f"results.{file_type}", f"{file_type} bytes".encode())
    return buffer.getvalue()


def make_response(status_code: int, content: bytes, content_type: str) -> requests.Response:
    response = requests.Response()
    response.status_code = status_code
    response._content = content
    response.headers["content-type"] = content_type
    return response


class SaveBundleFilesTests(unittest.TestCase):
    def setUp(self):
        self.results_dir = Path(tempfile.mkdtemp())

    def save(self, members, reporting_options):
        bundle = zipfile.ZipFile(io.BytesIO(make_bundle(members)))
        with patch.object(api_utils.console, "print"):
            return api_utils.save_bundle_files(bundle, PROBLEM, self.results_dir, reporting_options)

    def test_saves_every_requested_file_under_the_result_stem(self):
        paths, saved = self.save(("xlsx", "pdf", "pickle"), ALL_FILES)
        self.assertEqual(saved, [True, True, True])
        stem = api_utils.result_file_stem(PROBLEM)
        self.assertEqual([p.name for p in paths], [f"{stem}.xlsx", f"{stem}.pdf", f"{stem}.pickle"])
        self.assertEqual(paths[1].read_bytes(), b"pdf bytes")

    def test_skips_files_not_requested(self):
        options = dict(ALL_FILES, save_plots_to_pickle=False)
        paths, saved = self.save(("xlsx", "pdf", "pickle"), options)
        self.assertEqual(saved, [True, True, False])
        self.assertFalse(paths[2].exists())

    def test_a_file_missing_from_the_bundle_is_not_saved(self):
        # A run without figures, such as a design without plots, returns only the workbook
        paths, saved = self.save(("xlsx",), ALL_FILES)
        self.assertEqual(saved, [True, False, False])
        self.assertFalse(paths[1].exists())


class RunAppResponseTests(unittest.TestCase):
    """run_app from the API's response to the saved files, with paths, sign-in and validation replaced."""

    def setUp(self):
        root = Path(tempfile.mkdtemp())
        self.results_path = root / "results"
        problems_path = root / "problems"
        problems_path.mkdir()
        self.problem_file = problems_path / "BundleTest.py"
        self.problem_file.write_text("def Problem():\n    return {}\n")
        patches = [
            patch.object(api_utils, "setup_paths", return_value=("https://api.test", self.results_path, problems_path)),
            patch.object(api_utils, "get_token", return_value="token"),
            patch.object(api_utils, "validate_problem_module", return_value=True),
            patch.object(api_utils.console, "print"),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def run_with_response(self, response):
        with patch.object(api_utils.requests, "post", return_value=response) as post:
            result = api_utils.run_app(
                RUN_CONFIGURATION, ALL_FILES, {}, {}, {}, profile_name="default", problem_file_path=self.problem_file
            )
        return result, post

    def test_asks_for_the_zip_and_saves_its_files(self):
        response = make_response(201, make_bundle(), "application/zip")
        result, post = self.run_with_response(response)
        self.assertEqual(post.call_args.kwargs["headers"]["Accept"], "application/zip")
        self.assertEqual(result, PROBLEM)
        stem = api_utils.result_file_stem(PROBLEM)
        saved = {p.name for p in self.results_path.rglob("*") if p.is_file()}
        for name in (f"{stem}.json", f"{stem}.xlsx", f"{stem}.pdf", f"{stem}.pickle"):
            self.assertIn(name, saved)

    def test_a_response_that_is_not_a_zip_stops_with_a_message(self):
        # An API version that answers with JSON: the CLI must not crash on the missing zip
        response = make_response(201, json.dumps(PROBLEM).encode(), "application/json")
        with self.assertRaises(SystemExit):
            self.run_with_response(response)
        printed = " ".join(str(c.args[0]) for c in api_utils.console.print.call_args_list if c.args)
        self.assertIn("unexpected response", printed)
        self.assertIn("pip install --upgrade brinkpy", printed)

    def test_an_outdated_cli_refused_by_the_api_shows_the_api_message(self):
        message = "This version of Brinkpy CLI is no longer supported. Update it with: pip install --upgrade brinkpy"
        response = make_response(426, json.dumps({"detail": message}).encode(), "application/json")
        with patch.object(api_utils, "handle_other_http_errors") as handled, self.assertRaises(SystemExit):
            self.run_with_response(response)
        self.assertEqual(handled.call_args.args[0].status_code, 426)


if __name__ == "__main__":
    unittest.main()
