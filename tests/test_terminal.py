"""Tests for terminals without a display (GitHub Codespaces, Google Colab): file prompts, plots, and links."""

import io
import os
import pickle
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rich.console import Console
from typer.testing import CliRunner

# Keep imports resilient in minimal test environments.
if "jwt" not in sys.modules:
    sys.modules["jwt"] = types.ModuleType("jwt")

if "filedialpy" not in sys.modules:
    filedialpy = types.ModuleType("filedialpy")
    filedialpy.openFile = lambda **kwargs: None
    sys.modules["filedialpy"] = filedialpy

from brinkpy.brinkpy import app
from brinkpy.utils import api_utils, billing_cli, terminal, terms_cli
from brinkpy.utils.api_utils import get_pickle_file_name, get_problem_file_name, show_figures_from_pickle
from brinkpy.utils.terminal import (
    choose_file_in_terminal,
    display_available,
    figure_windows_available,
    folder_markup,
    notebook_backend,
    print_link,
    typed_answers_possible,
)


# The environment a command run from a Jupyter notebook cell inherits from the notebook's Python (ipykernel)
NOTEBOOK = {"MPLBACKEND": "module://matplotlib_inline.backend_inline"}


def local_notebook():
    """Run as a command from a local Jupyter notebook cell: the inline backend, and no Google Colab variables."""
    colab = [name for name in os.environ if name.startswith("COLAB_")]
    patcher = patch.dict(os.environ, NOTEBOOK)
    patcher.start()
    for name in colab:
        del os.environ[name]
    return patcher


class TclError(Exception):
    """Stands in for tkinter.TclError, which the file dialog raises when no display is available."""


def make_files(folder: Path, names: list[str]) -> list[Path]:
    """Create the files, the first one newest and each one after it a second older."""
    paths = []
    now = time.time()
    for age, name in enumerate(names):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
        os.utime(path, (now - age, now - age))
        paths.append(path)
    return paths


class TestDisplayAvailable(unittest.TestCase):
    def test_linux_without_display(self):
        with patch.object(sys, "platform", "linux"), patch.dict(os.environ, {}, clear=True):
            self.assertFalse(display_available())

    def test_linux_with_x11_or_wayland(self):
        for variable in ("DISPLAY", "WAYLAND_DISPLAY"):
            with patch.object(sys, "platform", "linux"), patch.dict(os.environ, {variable: ":0"}, clear=True):
                self.assertTrue(display_available(), variable)

    def test_macos_and_windows(self):
        for platform_name in ("darwin", "win32"):
            with patch.object(sys, "platform", platform_name), patch.dict(os.environ, {}, clear=True):
                self.assertTrue(display_available(), platform_name)

    def test_agg_backend_has_no_figure_windows(self):
        self.assertFalse(figure_windows_available())
        with patch("matplotlib.get_backend", return_value="macosx"):
            self.assertTrue(figure_windows_available())


class TestNotebookCommands(unittest.TestCase):
    """Commands run with ! from a notebook cell: Jupyter on the user's computer can't pass typed answers, Colab can."""

    def setUp(self):
        self.addCleanup(local_notebook().stop)

    def test_notebook_backend_is_seen(self):
        self.assertTrue(notebook_backend())
        with patch.dict(os.environ, {"MPLBACKEND": "agg"}):
            self.assertFalse(notebook_backend())

    def test_local_notebook_takes_no_typed_answers(self):
        self.assertFalse(typed_answers_possible())

    def test_colab_notebook_takes_typed_answers(self):
        with patch.dict(os.environ, {"COLAB_RELEASE_TAG": "release-colab"}):
            self.assertTrue(typed_answers_possible())

    def test_terminal_takes_typed_answers(self):
        with patch.dict(os.environ, {"MPLBACKEND": ""}):
            self.assertTrue(typed_answers_possible())

    def test_inline_backend_has_no_figure_windows(self):
        with patch("matplotlib.get_backend", return_value="module://matplotlib_inline.backend_inline"):
            self.assertFalse(figure_windows_available())

    def test_file_list_is_not_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = make_files(Path(tmp), ["A.py"])
            with patch.object(terminal.console, "input") as input_mock, patch.object(terminal.console, "print") as out:
                self.assertIsNone(choose_file_in_terminal(files, "problem file"))
        input_mock.assert_not_called()
        self.assertIn("--problem-file", str(out.call_args.args[0]))

    def test_terms_are_not_asked(self):
        with (
            patch.object(terms_cli.sys.stdin, "isatty", return_value=True),  # a notebook runs commands in a terminal
            patch.object(terms_cli.console, "input") as input_mock,
            patch.object(terms_cli.console, "print") as out,
        ):
            self.assertFalse(terms_cli.ask_to_accept())
        input_mock.assert_not_called()
        self.assertIn("brinkpy user terms --yes", str(out.call_args.args[0]))

    def test_checkout_is_not_offered_as_a_question(self):
        with (
            patch.object(billing_cli, "error_detail", return_value=("Your free trial ended.", None, "trial_ended")),
            patch.object(billing_cli.console, "input") as input_mock,
            patch.object(billing_cli, "subscribe") as subscribe_mock,
            patch.object(billing_cli.console, "print") as out,
        ):
            self.assertTrue(billing_cli.handle_run_refused(None))
        input_mock.assert_not_called()
        subscribe_mock.assert_not_called()
        self.assertIn("brinkpy user subscribe", str(out.call_args.args[0]))

    def test_copying_examples_is_not_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            problems = Path(tmp, "problems")
            problems.mkdir()
            with (
                patch.object(api_utils, "setup_paths", return_value=("http://api", Path(tmp, "results"), problems)),
                patch.object(api_utils, "get_token", return_value="token"),
                patch.object(api_utils.console, "input") as input_mock,
                patch.object(api_utils, "copy_examples_to_working_dir") as copy_mock,
            ):
                with self.assertRaises(SystemExit):
                    api_utils.run_app({"run_type": "analyze"}, {}, {}, {}, {})
        input_mock.assert_not_called()
        copy_mock.assert_not_called()

    def test_profile_delete_is_not_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp, "mine.yaml")
            profile.write_text("{}")
            with patch("brinkpy.brinkpy.get_profiles_dir", return_value=Path(tmp)):
                result = CliRunner().invoke(app, ["profile", "delete", "mine"])
            self.assertTrue(profile.exists())
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertIn("can't ask you to", " ".join(result.output.split()))  # the console wraps the line

    def test_plots_message_gives_code_for_the_notebook(self):
        with tempfile.TemporaryDirectory() as tmp:
            pickle_file = Path(tmp, "Run-ab12c.pickle")
            pickle_file.touch()
            pickle_file.with_suffix(".pdf").write_bytes(b"%PDF")
            with patch.object(api_utils.console, "print") as out:
                api_utils.report_no_figure_windows(pickle_file.with_suffix(".pdf"))
        printed = [str(call.args[0]) for call in out.call_args_list]
        self.assertTrue(any("figs = pickle.load(open(" in line and "Run-ab12c.pickle" in line for line in printed))

    def test_plots_message_says_which_matplotlib_and_to_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            pickle_file = Path(tmp, "Run-ab12c.pickle")
            pickle_file.touch()
            with patch.object(api_utils.console, "print") as out:
                api_utils.report_no_figure_windows(pickle_file.with_suffix(".pdf"))
        printed = " ".join(str(call.args[0]) for call in out.call_args_list)
        series = ".".join(matplotlib.__version__.split(".")[:2])
        self.assertIn(f"Matplotlib {series}", printed)
        self.assertIn("Restart session", printed)

    def test_plots_message_has_no_notebook_code_in_a_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            pickle_file = Path(tmp, "Run-ab12c.pickle")
            pickle_file.touch()
            pickle_file.with_suffix(".pdf").write_bytes(b"%PDF")
            with patch.dict(os.environ, {"MPLBACKEND": ""}), patch.object(api_utils.console, "print") as out:
                api_utils.report_no_figure_windows(pickle_file.with_suffix(".pdf"))
        self.assertFalse(any("pickle.load" in str(call.args[0]) for call in out.call_args_list))


class TestChooseFileInTerminal(unittest.TestCase):
    def choose(self, answers, files, **kwargs):
        with patch.object(terminal.console, "input", side_effect=answers):
            return choose_file_in_terminal(files, "problem file", **kwargs)

    def test_enter_chooses_most_recent(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, older = make_files(Path(tmp), ["New.py", "Old.py"])
            self.assertEqual(self.choose([""], [older, newest]), newest)

    def test_list_is_alphabetical_and_enter_chooses_most_recent(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, middle, oldest = make_files(Path(tmp), ["B.py", "C.py", "A.py"])
            self.assertEqual(self.choose(["1"], [middle, oldest, newest]), oldest)  # A.py
            self.assertEqual(self.choose(["3"], [middle, oldest, newest]), middle)  # C.py
            self.assertEqual(self.choose([""], [middle, oldest, newest]), newest)  # B.py, number 2

    def test_newest_first_numbers_from_the_most_recent(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, middle, oldest = make_files(Path(tmp), ["C.py", "A.py", "B.py"])
            self.assertEqual(self.choose(["3"], [middle, oldest, newest], newest_first=True), oldest)
            self.assertEqual(self.choose([""], [middle, oldest, newest], newest_first=True), newest)

    def test_invalid_answer_asks_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, older = make_files(Path(tmp), ["New.py", "Old.py"])
            self.assertEqual(self.choose(["x", "7", "2"], [newest, older]), older)

    def test_gives_up_after_three_invalid_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = make_files(Path(tmp), ["A.py"])
            self.assertIsNone(self.choose(["0", "x", "9"], files))

    def test_end_of_input_returns_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = make_files(Path(tmp), ["A.py"])
            self.assertIsNone(self.choose(EOFError(), files))

    def test_no_files_returns_none_without_asking(self):
        with patch.object(terminal.console, "input") as input_mock:
            self.assertIsNone(choose_file_in_terminal([], "problem file"))
        input_mock.assert_not_called()

    def test_max_listed_keeps_the_most_recent(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = make_files(Path(tmp), ["D.py", "C.py", "B.py", "A.py"])
            self.assertIsNone(self.choose(["3", "3", "3"], files, max_listed=2, newest_first=True))
            self.assertEqual(self.choose(["2"], files, max_listed=2, newest_first=True), files[1])


class TestProblemFilePrompt(unittest.TestCase):
    def test_no_display_asks_in_the_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, _ = make_files(Path(tmp), ["New.py", "Old.py"])
            with (
                patch.object(api_utils, "display_available", return_value=False),
                patch.object(api_utils.filedialpy, "openFile") as dialog_mock,
                patch.object(terminal.console, "input", return_value=""),
            ):
                self.assertEqual(get_problem_file_name(Path(tmp)), newest)
        dialog_mock.assert_not_called()

    def test_failed_dialog_asks_in_the_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, older = make_files(Path(tmp), ["New.py", "Old.py"])
            with (
                patch.object(api_utils, "display_available", return_value=True),
                patch.object(api_utils.filedialpy, "openFile", side_effect=TclError("no display name")),
                patch.object(terminal.console, "input", return_value="2"),
            ):
                self.assertEqual(get_problem_file_name(Path(tmp)), older)

    def test_dialog_is_used_when_a_display_is_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, older = make_files(Path(tmp), ["New.py", "Old.py"])
            with (
                patch.object(api_utils, "display_available", return_value=True),
                patch.object(api_utils.filedialpy, "openFile", return_value=str(older)),
                patch.object(terminal.console, "input") as input_mock,
            ):
                self.assertEqual(get_problem_file_name(Path(tmp)), older)
        input_mock.assert_not_called()


class TestPlotsFilePrompt(unittest.TestCase):
    def test_failed_dialog_asks_in_the_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, _ = make_files(Path(tmp), ["2026-12-29/10-00-00/B.pickle", "2026-12-28/09-00-00/A.pickle"])
            with (
                patch.object(api_utils.filedialpy, "openFile", side_effect=TclError("no display name")),
                patch.object(terminal.console, "input", return_value=""),
            ):
                self.assertEqual(get_pickle_file_name(Path(tmp)), newest)


class TestPlotsWithoutFigureWindows(unittest.TestCase):
    def test_given_file_points_to_its_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            pickle_file = Path(tmp, "plots.pickle")
            with open(pickle_file, "wb") as f:
                pickle.dump([plt.figure()], f)
            plt.close("all")
            pickle_file.with_suffix(".pdf").write_bytes(b"%PDF")
            with patch.object(api_utils, "report_no_figure_windows") as report_mock:
                self.assertFalse(show_figures_from_pickle(pickle_file))
        report_mock.assert_called_once_with(pickle_file.with_suffix(".pdf"))

    def test_command_without_argument_points_to_latest_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            newest, older = make_files(Path(tmp), ["2026-12-29/10-00-00/B.pickle", "2026-12-28/09-00-00/A.pickle"])
            for path in (older, newest):
                path.with_suffix(".pdf").write_bytes(b"%PDF")
            with (
                patch("brinkpy.brinkpy.ensure_runtime_dirs"),
                patch("brinkpy.brinkpy.get_results_dir", return_value=Path(tmp)),
                patch("brinkpy.brinkpy.get_pickle_file_name") as picker_mock,
                patch.object(api_utils.console, "print") as print_mock,
            ):
                result = CliRunner().invoke(app, ["plots"])
        self.assertEqual(result.exit_code, 1, result.output)
        picker_mock.assert_not_called()
        printed = " ".join(str(call.args[0]) for call in print_mock.call_args_list if call.args)
        self.assertIn("Figure windows can't open", printed)
        self.assertIn("B.pdf", printed)
        self.assertNotIn("A.pdf", printed)

    def test_command_with_file_does_not_say_opening(self):
        with tempfile.TemporaryDirectory() as tmp:
            pickle_file = Path(tmp, "AT68-0c097.pickle")
            pickle_file.touch()
            pickle_file.with_suffix(".pdf").write_bytes(b"%PDF")
            with patch("brinkpy.brinkpy.ensure_runtime_dirs"):
                result = CliRunner().invoke(app, ["plots", str(pickle_file)])
        self.assertEqual(result.exit_code, 1, result.output)
        self.assertNotIn("Opening plots", result.output)

    def test_no_pdf_says_where_pdfs_are_saved(self):
        with patch.object(api_utils.console, "print") as print_mock:
            api_utils.report_no_figure_windows(None, most_recent=True)
        printed = " ".join(str(call.args[0]) for call in print_mock.call_args_list)
        self.assertIn("PDF file in its results folder", printed)


class TestOpenResultFiles(unittest.TestCase):
    def run_open(self, display: bool):
        files = [Path("results/x/Run-ab12c.json"), Path("results/x/Run-ab12c.xlsx"), Path("results/x/Run-ab12c.pickle")]
        with (
            patch.object(api_utils, "display_available", return_value=display),
            patch.object(api_utils, "open_file_cross_platform") as open_mock,
            patch.object(api_utils.console, "print") as out,
        ):
            api_utils.open_result_files(files, [True, True, True])
        return open_mock, " ".join(str(call.args[0]) for call in out.call_args_list)

    def test_without_a_display_files_are_not_opened(self):
        open_mock, printed = self.run_open(display=False)
        open_mock.assert_not_called()
        self.assertIn("can't be opened on this computer", printed)
        self.assertIn("results/x", printed)

    def test_with_a_display_files_are_opened_except_the_pickle(self):
        open_mock, _ = self.run_open(display=True)
        self.assertEqual([call.args[0].suffix for call in open_mock.call_args_list], [".json", ".xlsx"])


class TestFolderMarkup(unittest.TestCase):
    def test_link_with_a_display(self):
        folder = Path(tempfile.gettempdir()).resolve()
        with patch.object(terminal, "display_available", return_value=True):
            self.assertEqual(folder_markup(folder, "results/x"), f"[link={folder.as_uri()}]results/x[/link]")

    def test_plain_text_without_a_display(self):
        with patch.object(terminal, "display_available", return_value=False):
            self.assertEqual(folder_markup(Path(tempfile.gettempdir()).resolve(), "results/x"), "results/x")


class TestPrintLink(unittest.TestCase):
    LINK = "https://auth.example.com/activate?user_code=ABCD-EFGH&extra=" + "x" * 80

    def render(self, force_terminal: bool) -> str:
        buffer = io.StringIO()
        narrow = Console(
            file=buffer, width=40, force_terminal=force_terminal, color_system="standard" if force_terminal else None
        )
        with patch.object(terminal, "console", narrow):
            print_link(self.LINK)
        return buffer.getvalue()

    def test_long_link_is_not_broken_into_lines(self):
        output = self.render(force_terminal=False)
        self.assertEqual(output, self.LINK + "\n")

    def test_link_in_a_terminal_is_plain_text_on_one_line(self):
        output = self.render(force_terminal=True)
        self.assertNotIn("\x1b]8;", output)  # no OSC 8 hyperlink, which Colab's notebook output hides
        self.assertIn(self.LINK, output)
        self.assertEqual(output.count("\n"), 1)


if __name__ == "__main__":
    unittest.main()
