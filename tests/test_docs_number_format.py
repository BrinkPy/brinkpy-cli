"""
Numbers in the docs follow the Excel report's rule for scientific notation (docs/STYLE.md, "Numbers"): a value below
0.01 in magnitude is scientific, written 2.111 × 10⁻³ in the prose and 2.111e−3 in tables. Code, inline code, link
targets, profile settings, notes quoted word for word and correlation matrices keep their own form.
"""

import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

# Pages whose numbers are settings, written as a user types them
SKIPPED_PAGES = {"STYLE.md", "profiles/profile-reference.md"}

# A plain decimal below 0.01 in magnitude, such as 0.002111 (0.000 alone is zero and allowed)
SMALL = re.compile(r"(?<![\w.])[−-]?0\.00\d*[1-9]\d*(?![\d])")
# E notation, such as 2.111e-3 or 2.884e+07
E_NOTATION = re.compile(r"(?<![\w.])([−-]?)\d+(?:\.\d+)?[eE]([−+-]?)(\d+)(?![\w])")
TIMES_TEN = re.compile(r"×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]")
# A hyphen used as the sign of a number, such as -1.339 (not a range like 10-20 or a word like non-negative), in
# tables and prose alike
HYPHEN_SIGN = re.compile(r"(?<![\w.\-−])-(?=\.?\d)")
# A note that Brinkpy reports, quoted word for word in a numbered list: "4. Monte Carlo: Completed ..."
NOTE_LINE = re.compile(r"^\s*\d+\. [A-Z][\w -]*(?: \([^)]*\))?: ")
# A table cell this long is prose, so the prose rule applies to it
PROSE_CELL_LENGTH = 80


def visible_text(line: str) -> str:
    """The line without link targets and without the numbers in inline code, whose names stay for is_setting."""
    line = re.sub(r"`([^`]*)`", lambda code: " " + re.sub(r"[\d.]", "", code.group(1)) + " ", line)
    return re.sub(r"\]\([^)]*\)", "]", line)


def is_setting(text: str, match: re.Match) -> bool:
    """A tolerance setting, such as "the 0.001 tolerance" or "design_xtol and design_gtol are 0.001"."""
    around = text[max(0, match.start() - 60) : match.end() + 20]
    return "tolerance" in around or "_xtol" in around or "_gtol" in around


def lines():
    """(page, line number, line, in a table, in a correlation table) outside code blocks."""
    for path in sorted(DOCS.rglob("*.md")):
        page = path.relative_to(DOCS).as_posix()
        if page in SKIPPED_PAGES:
            continue
        fence = False
        header = ""
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            in_table = stripped.startswith("|")
            if in_table and not header:
                header = stripped
            elif not in_table:
                header = ""
            yield page, number, line, in_table, "cor_x" in header


def prose_problems(text: str) -> list[str]:
    problems = []
    for match in SMALL.finditer(text):
        if not is_setting(text, match):
            problems.append(f"{match.group()} should be scientific, as in 2.111 × 10⁻³")
    for match in E_NOTATION.finditer(text):
        problems.append(f"{match.group()} should be written with × 10 in the prose")
    return problems


def table_problems(text: str) -> list[str]:
    problems = []
    for match in SMALL.finditer(text):
        problems.append(f"{match.group()} should be scientific, as in 2.111e−3")
    for match in E_NOTATION.finditer(text):
        sign, exponent_sign, exponent = match.groups()
        if sign == "-" or exponent_sign in ("-", "+") or exponent.startswith("0"):
            problems.append(f"{match.group()} should use the Unicode minus and no plus or leading zero, as in 2.111e−3")
    if TIMES_TEN.search(text):
        problems.append("× 10 should be e notation in a table, as in 2.9e7")
    return problems


class TestDocsNumberFormat(unittest.TestCase):
    def test_numbers_follow_the_rule(self):
        found = []
        for page, number, line, in_table, correlation_table in lines():
            problems = []
            if not NOTE_LINE.match(line):
                text = visible_text(line)
                for match in HYPHEN_SIGN.finditer(text):
                    problems.append(f"the sign of -{text[match.end():].split()[0]} should be the Unicode minus (−)")
            if correlation_table or NOTE_LINE.match(line):
                found += [f"{page}:{number}: {problem}" for problem in problems]
                continue
            if in_table:
                for cell in visible_text(line).strip().strip("|").split("|"):
                    problems += prose_problems(cell) if len(cell.strip()) > PROSE_CELL_LENGTH else table_problems(cell)
            else:
                problems += prose_problems(visible_text(line))
            found += [f"{page}:{number}: {problem}" for problem in problems]
        self.assertEqual(found, [], "\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
