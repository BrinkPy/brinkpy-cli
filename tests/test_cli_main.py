import unittest
import importlib

class TestBrinkpyCliMain(unittest.TestCase):
    def test_main_module_imports(self):
        # Ensure __main__ imports without triggering execution
        mod = importlib.import_module('brinkpy.__main__')
        self.assertTrue(hasattr(mod, '__name__'))

    def test_entrypoint_callable(self):
        # Ensure brinkpy.main exists and is callable
        from brinkpy import main
        self.assertTrue(callable(main))

    def test_version_option(self):
        # Prints the installed version and exits without creating the project folders
        import os
        import tempfile

        import click
        from typer.testing import CliRunner

        from brinkpy import __version__
        from brinkpy.brinkpy import app

        previous_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                os.chdir(temp_dir)
                for flag in ("--version", "-V"):
                    result = CliRunner().invoke(app, [flag])
                    self.assertEqual(result.exit_code, 0, result.output)
                    # unstyle: a terminal that sets FORCE_COLOR makes Rich color the version numbers
                    self.assertIn(f"brinkpy {__version__}", click.unstyle(result.output))
                self.assertEqual(os.listdir(temp_dir), [])
            finally:
                os.chdir(previous_cwd)



class TestStaleCompletionVariables(unittest.TestCase):
    """Completion variables left set after an interrupted Tab press must not stop a command from running."""

    def test_leftover_variables_are_removed_when_the_command_has_arguments(self):
        from brinkpy.brinkpy import clear_stale_completion_variables

        environ = {
            "_BRINKPY_COMPLETE": "complete_powershell",
            "_TYPER_COMPLETE_ARGS": "brinkpy profile new",
            "PATH": "/usr/bin",
        }
        self.assertTrue(clear_stale_completion_variables(["brinkpy", "profile", "new", "test1"], environ))
        self.assertEqual(environ, {"PATH": "/usr/bin"})

    def test_a_real_completion_request_is_kept(self):
        # The completion scripts start brinkpy with no arguments
        from brinkpy.brinkpy import clear_stale_completion_variables

        environ = {"_BRINKPY_COMPLETE": "complete_zsh", "_TYPER_COMPLETE_ARGS": "brinkpy pro"}
        self.assertFalse(clear_stale_completion_variables(["brinkpy"], environ))
        self.assertIn("_BRINKPY_COMPLETE", environ)

    def test_nothing_happens_without_completion_variables(self):
        from brinkpy.brinkpy import clear_stale_completion_variables

        environ = {"PATH": "/usr/bin"}
        self.assertFalse(clear_stale_completion_variables(["brinkpy", "--version"], environ))
        self.assertEqual(environ, {"PATH": "/usr/bin"})

    def test_a_command_runs_with_leftover_variables(self):
        # End to end: brinkpy --version with the variables of the Windows report still set
        import os
        import subprocess
        import sys
        from pathlib import Path

        from brinkpy import __version__

        env = dict(os.environ, _BRINKPY_COMPLETE="complete_powershell", _TYPER_COMPLETE_ARGS="brinkpy profile new")
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
        result = subprocess.run(
            [sys.executable, "-m", "brinkpy", "--version"], env=env, capture_output=True, text=True, timeout=120
        )
        self.assertIn(f"brinkpy {__version__}", result.stdout, result.stderr)


if __name__ == "__main__":
    unittest.main()
