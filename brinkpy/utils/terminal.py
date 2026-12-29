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


def display_available() -> bool:
    """
    True when a window can open. On Linux a window needs an X11 or Wayland display, which cloud terminals such as
    GitHub Codespaces and Google Colab don't have. macOS and Windows always have one.
    """
    if sys.platform.startswith("linux"):
        return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    return True


def figure_windows_available() -> bool:
    """True when Matplotlib's backend can open figure windows, False for a file-only backend such as Agg."""
    import matplotlib
    from matplotlib.backends import BackendFilter, backend_registry

    return matplotlib.get_backend().lower() not in backend_registry.list_builtin(BackendFilter.NON_INTERACTIVE)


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
