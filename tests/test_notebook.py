"""Tests for brinkpy.notebook.show_plots, which shows a run's plots below a Jupyter notebook cell."""

import contextlib
import io
import json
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

# Keep imports resilient in minimal test environments.
if "jwt" not in sys.modules:
    sys.modules["jwt"] = types.ModuleType("jwt")

if "filedialpy" not in sys.modules:
    filedialpy = types.ModuleType("filedialpy")
    filedialpy.openFile = lambda **kwargs: None
    sys.modules["filedialpy"] = filedialpy

from brinkpy import notebook
from brinkpy.notebook import show_plots


def save_run(folder: Path, title: str, age: float = 0.0) -> Path:
    """Save a run folder with a pickle of one figure titled `title`, `age` seconds old."""
    folder.mkdir(parents=True, exist_ok=True)
    fig = plt.figure()
    fig.suptitle(title)
    pickle_path = folder / f"{title}-ab12c.pickle"
    with open(pickle_path, "wb") as f:
        pickle.dump([fig], f)
    plt.close("all")
    when = time.time() - age
    os.utime(pickle_path, (when, when))
    return pickle_path


def shown_titles() -> list[str]:
    """Titles of the figures that loading restored to pyplot, the ones a notebook draws below the cell."""
    return [plt.figure(n).get_suptitle() for n in plt.get_fignums()]


class TestShowPlots(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.results = Path(tmp.name, "results")
        self.addCleanup(plt.close, "all")
        for patcher in (
            patch("brinkpy.utils.path_helpers.get_results_dir", return_value=self.results),
            patch.object(notebook, "_loaded_matplotlib_is_installed_one", return_value=(True, "3.11.2", "3.11.2")),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def show(self, *args) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertIsNone(show_plots(*args))
        return out.getvalue()

    def test_newest_run_by_default(self):
        save_run(self.results / "2026-12-29" / "10-00-00", "Older", age=60)
        save_run(self.results / "2026-12-30" / "11-37-35", "Newest")
        self.assertEqual(self.show(), "")
        self.assertEqual(shown_titles(), ["Newest"])

    def test_given_run_folder(self):
        older = self.results / "2026-12-29" / "10-00-00"
        save_run(older, "Older", age=60)
        save_run(self.results / "2026-12-30" / "11-37-35", "Newest")
        self.show(str(older))
        self.assertEqual(shown_titles(), ["Older"])

    def test_given_pickle_file(self):
        pickle_path = save_run(self.results / "2026-12-29" / "10-00-00", "Older", age=60)
        save_run(self.results / "2026-12-30" / "11-37-35", "Newest")
        self.show(pickle_path)
        self.assertEqual(shown_titles(), ["Older"])

    def test_no_plots_says_so(self):
        printed = self.show()
        self.assertIn("No plots found in the results folder", printed)
        self.assertEqual(shown_titles(), [])

    def test_folder_without_plots_says_so(self):
        empty = self.results / "2026-12-30" / "11-37-35"
        empty.mkdir(parents=True)
        self.assertIn(f"No plots found in {empty}", self.show(empty))

    def test_unreadable_pickle_gives_guidance_not_a_traceback(self):
        run = self.results / "2026-12-30" / "11-37-35"
        run.mkdir(parents=True)
        pickle_path = run / "Run-ab12c.pickle"
        pickle_path.write_bytes(b"not a pickle")
        pickle_path.with_suffix(".pdf").write_bytes(b"%PDF")
        printed = self.show()
        self.assertIn("Could not open the plots", printed)
        self.assertIn("pip install --upgrade brinkpy", printed)
        self.assertIn(str(pickle_path.with_suffix(".pdf")), printed)

    def test_recorded_versions_give_advice(self):
        pickle_path = save_run(self.results / "2026-12-30" / "11-37-35", "Run")
        pickle_path.with_suffix(".json").write_text(json.dumps({"PlotVersions": {"matplotlib": "3.4.1"}}))
        self.assertIn("matplotlib==3.4.*", self.show())


class TestLoadedMatplotlib(unittest.TestCase):
    def test_older_loaded_matplotlib_asks_for_a_restart_and_loads_nothing(self):
        with (
            patch.object(notebook, "_loaded_matplotlib_is_installed_one", return_value=(False, "3.10.0", "3.11.2")),
            patch.object(notebook, "_find_pickle") as find_mock,
        ):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                show_plots()
        find_mock.assert_not_called()
        self.assertIn("Matplotlib 3.10.0 loaded, but 3.11.2 is installed", out.getvalue())
        self.assertIn("Restart session", out.getvalue())

    def test_versions_compare_the_loaded_and_the_installed_matplotlib(self):
        with patch.object(notebook, "version", return_value="9.9.9"):
            same, loaded, installed = notebook._loaded_matplotlib_is_installed_one()
        self.assertFalse(same)
        self.assertEqual((loaded, installed), (matplotlib.__version__, "9.9.9"))
        with patch.object(notebook, "version", return_value=matplotlib.__version__):
            self.assertTrue(notebook._loaded_matplotlib_is_installed_one()[0])


if __name__ == "__main__":
    unittest.main()
