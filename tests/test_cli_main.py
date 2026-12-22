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
                    self.assertIn(f"brinkpy {__version__}", result.output)
                self.assertEqual(os.listdir(temp_dir), [])
            finally:
                os.chdir(previous_cwd)


if __name__ == "__main__":
    unittest.main()
