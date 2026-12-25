import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from typer.testing import CliRunner

from brinkpy.brinkpy import app
from brinkpy.utils import api_utils
from brinkpy.utils.path_helpers import list_packaged_example_problems


class TempProjectFolder(unittest.TestCase):
    def setUp(self):
        self.previous_cwd = Path.cwd()
        self.temp_dir = tempfile.TemporaryDirectory()
        os.chdir(self.temp_dir.name)
        self.problems = Path(self.temp_dir.name) / "problems"

    def tearDown(self):
        os.chdir(self.previous_cwd)
        self.temp_dir.cleanup()


class TestExamplesCommands(TempProjectFolder):
    def test_list_is_sorted(self):
        names = list_packaged_example_problems()
        self.assertGreater(len(names), 10)
        self.assertEqual(names, sorted(names))

    def test_copy_keeps_edited_files_without_force(self):
        CliRunner().invoke(app, ["examples", "copy"])
        edited = self.problems / "AuBeck1.py"
        edited.write_text("# edited\n")
        result = CliRunner().invoke(app, ["examples", "copy"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("Files that were already there were kept.", " ".join(result.output.split()))
        self.assertNotIn("Overwrite=", result.output)
        self.assertEqual(edited.read_text(), "# edited\n")

    def test_copy_with_force_replaces_edited_files(self):
        CliRunner().invoke(app, ["examples", "copy"])
        edited = self.problems / "AuBeck1.py"
        edited.write_text("# edited\n")
        result = CliRunner().invoke(app, ["examples", "copy", "--force"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("Existing files with the same names were replaced.", " ".join(result.output.split()))
        self.assertNotEqual(edited.read_text(), "# edited\n")

    def test_failures_exit_with_an_error_code(self):
        with mock.patch("brinkpy.brinkpy.copy_examples_to_working_dir", side_effect=RuntimeError("disk full")):
            self.assertEqual(CliRunner().invoke(app, ["examples", "copy"]).exit_code, 1)
        with mock.patch("brinkpy.brinkpy.list_packaged_example_problems", side_effect=RuntimeError("broken")):
            self.assertEqual(CliRunner().invoke(app, ["examples", "list"]).exit_code, 1)
        with mock.patch("brinkpy.brinkpy.get_profiles_dir", side_effect=RuntimeError("broken")):
            self.assertEqual(CliRunner().invoke(app, ["profile", "list"]).exit_code, 1)


class TestRunWithEmptyProblemsFolder(TempProjectFolder):
    def test_offer_to_copy_does_not_overwrite(self):
        # The run stops after copying because no problem file is chosen in the file picker
        self.problems.mkdir()
        with (
            mock.patch.object(api_utils, "get_token", return_value="token"),
            mock.patch.object(api_utils.console, "input", return_value="y"),
            mock.patch.object(api_utils, "copy_examples_to_working_dir") as copy_examples,
            mock.patch.object(api_utils, "get_problem_file_name", return_value=None),
        ):
            with self.assertRaises(SystemExit):
                api_utils.run_app({"run_type": "analyze"}, {}, {}, {}, {})
        copy_examples.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
