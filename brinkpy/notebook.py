"""
notebook.py
Helpers for Jupyter notebooks, including Google Colab, where Brinkpy runs from cells such as `!brinkpy analyze`.
Copyright (c) 2025 Cesar Carrasco. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""

import pickle
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

__all__ = ["show_plots"]


def _loaded_matplotlib_is_installed_one() -> tuple[bool, str, str]:
    """
    Whether the Matplotlib this Python has loaded is the one installed on disk, with both versions. A notebook keeps
    the Matplotlib it started with until its kernel restarts, and Google Colab starts with an older one than Brinkpy
    installs.
    """
    import matplotlib

    try:
        installed = version("matplotlib")
    except PackageNotFoundError:
        installed = matplotlib.__version__
    return matplotlib.__version__ == installed, matplotlib.__version__, installed


def _find_pickle(run: str | Path | None) -> Path | None:
    """The pickle file of plots to show: the given file, the one in the given run folder, or the newest one."""
    from brinkpy.utils.path_helpers import get_results_dir

    if run is None:
        candidates = list(get_results_dir().rglob("*.pickle"))
    else:
        path = Path(run)
        if path.is_file():
            return path
        candidates = list(path.glob("*.pickle")) if path.is_dir() else []
    return max(candidates, default=None, key=lambda p: p.stat().st_mtime)


def show_plots(run: str | Path | None = None) -> None:
    """
    Show the plots of a Brinkpy run below the notebook cell.

    Args:
        run: A run folder in results/, such as "results/2026-12-30/11-37-35", or the run's .pickle file. Without it,
            the plots of the newest run that made plots.
    """
    from brinkpy.utils.api_utils import plot_version_advice, recorded_plot_versions

    same, loaded, installed = _loaded_matplotlib_is_installed_one()
    if not same:
        print(
            f"This notebook has Matplotlib {loaded} loaded, but {installed} is installed, the version Brinkpy "
            "installed. Restart the notebook's kernel and run this cell again (in Colab: Runtime, then Restart session)."
        )
        return

    pickle_path = _find_pickle(run)
    if pickle_path is None:
        where = f"in {run}" if run is not None else "in the results folder"
        print(f"No plots found {where}. Runs save plots only when they make them, for example with --plot-pdfs.")
        return

    advice = plot_version_advice(recorded_plot_versions(pickle_path))
    for line in advice:
        print(line)
    try:
        with open(pickle_path, "rb") as f:
            # Loading the figures is enough: the notebook draws the figures a cell opens
            pickle.load(f)
    except Exception as e:
        print(f"Could not open the plots in {pickle_path} ({type(e).__name__}: {e}).")
        if not advice:
            print("The plots open with the Matplotlib and NumPy versions Brinkpy installs: pip install --upgrade brinkpy")
        pdf_path = pickle_path.with_suffix(".pdf")
        if pdf_path.is_file():
            print(f"The same plots are in the PDF file: {pdf_path}")
