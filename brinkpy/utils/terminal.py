"""
terminal.py
Helpers for terminals without a display, such as GitHub Codespaces and Google Colab, where no file dialog or figure
window can open, and for printing links that stay clickable when the terminal wraps them.
Copyright (c) 2025 Cesar Carrasco. Licensed under the Apache License, Version 2.0 (see LICENSE).
"""

import os
import sys
from pathlib import Path

from rich.console import Console
from rich.text import Text

from brinkpy.utils.icons import ICON_ASK, ICON_WARN

console = Console()

# Tries allowed for a number typed at the file prompt before it gives up
CHOICE_TRIES = 3

# Start of the messages shown instead of a question where typed answers can't reach the command
NO_TYPED_ANSWERS = "A notebook cell can't take a typed answer,"


def display_available() -> bool:
    """
    True when a window can open. On Linux a window needs an X11 or Wayland display, which cloud terminals such as
    GitHub Codespaces and Google Colab don't have. macOS and Windows always have one.
    """
    if sys.platform.startswith("linux"):
        return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    return True


def notebook_backend() -> bool:
    """
    True in a command run from a Jupyter notebook, including Google Colab. The notebook's Python (ipykernel) sets
    MPLBACKEND to its inline backend, and the commands run from its cells inherit it.
    """
    return os.environ.get("MPLBACKEND", "").lower().startswith("module://matplotlib_inline")


def typed_answers_possible() -> bool:
    """
    False in a command run from a cell of a Jupyter notebook on the user's computer or a Jupyter server, which shows
    the output but can't pass typed answers to the command, so a question would wait forever. Google Colab's notebook
    passes them, as a terminal does.
    """
    if not notebook_backend():
        return True
    return any(name.startswith("COLAB_") for name in os.environ)


def figure_windows_available() -> bool:
    """
    True when Matplotlib's backend can open figure windows. False for a file-only backend such as Agg, and for the
    inline backend of a notebook, which draws only in the notebook's own Python, not in a command run from it.
    """
    import matplotlib
    from matplotlib.backends import BackendFilter, backend_registry

    backend = matplotlib.get_backend().lower()
    if "matplotlib_inline" in backend:
        return False
    return backend not in backend_registry.list_builtin(BackendFilter.NON_INTERACTIVE)


def print_link(url: str, style: str = "bold blue") -> None:
    """
    Print a URL on a line of its own without Rich's line breaks. A long link that Rich breaks into lines is no longer
    one clickable link, so the terminal wraps it instead and still finds the whole link. The URL is plain text, not a
    terminal hyperlink (OSC 8): Google Colab's notebook output hides the text of a hyperlink.
    """
    console.print(Text(url, style=style), soft_wrap=True)


def folder_markup(path: Path, text: str) -> str:
    """
    Rich markup that shows text as a link that opens the folder, on a computer with a display. Elsewhere it is plain
    text: a file link can't open a folder of a remote machine, and Google Colab's notebook output hides a terminal
    hyperlink (OSC 8) and everything printed after it.
    """
    if display_available():
        return f"[link={path.as_uri()}]{text}[/link]"
    return text


def shown_path(path: Path) -> str:
    """The path relative to the current folder when it is inside it, as the user would type it."""
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def choose_file_in_terminal(
    files: list[Path], what: str, max_listed: int | None = None, newest_first: bool = False
) -> Path | None:
    """
    Text replacement for a file dialog: list the files with numbers and read the number the user types. Enter chooses
    the most recently changed file, as the dialog preselects it. The list is alphabetical, or newest first with
    newest_first, and max_listed keeps only the newest files. Returns None when there are no files or no valid answer.
    """
    if not files:
        return None
    if not typed_answers_possible():
        hint = ""
        if what == "problem file":
            hint = " Give it in the command instead, with --problem-file problems/<name>.py"
        console.print(f"{ICON_WARN} {NO_TYPED_ANSWERS} so Brinkpy can't ask for the {what}.{hint}")
        return None
    by_age = sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)
    kept = by_age[:max_listed] if max_listed else by_age
    listed = kept if newest_first else sorted(kept, key=lambda p: shown_path(p).lower())
    default = listed.index(by_age[0]) + 1
    for number, path in enumerate(listed, start=1):
        note = " (most recently changed)" if number == default and not newest_first else ""
        console.print(f"  {number:>2}. {shown_path(path)}{note}")
    if len(by_age) > len(kept):
        console.print(f"      ({len(by_age) - len(kept)} older files not listed)")

    for _ in range(CHOICE_TRIES):
        try:
            answer = console.input(f"{ICON_ASK} Type the number of the {what}, or press Enter for {default}: ").strip()
        except (EOFError, KeyboardInterrupt):
            return None
        if not answer:
            return listed[default - 1]
        if answer.isdigit() and 1 <= int(answer) <= len(listed):
            return listed[int(answer) - 1]
        console.print(f"{ICON_WARN} Type a number from 1 to {len(listed)}.")
    return None
