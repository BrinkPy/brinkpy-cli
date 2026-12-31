"""
The citation rules of docs/STYLE.md, checked on every page under docs/, so that a citation in another style fails
before it is pushed. Each check prints every line it finds, with its file and line number.
"""

import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

# Pages whose purpose is to give a citation to copy: they show the DOI as visible text, <https://doi.org/...>
COPY_PAGES = {"index.md", "software-references/cli.md", "software-references/api.md"}

# A line with a full reference: an author list followed by the year, as in "Hu, Z., and Du, X. (2019)."
REFERENCE = re.compile(r"\((?:19|20)\d\d[a-z]?\)\.")

FULL_REFERENCE_CHECKS = {
    "the paper title is in italics (only the journal or proceedings name is)": re.compile(
        r"\)\. \*[^*]+\*\. (?:In )?\*[^*]+\*"
    ),
    "a page range uses a hyphen instead of an en dash (–)": re.compile(r"(?<![\d.])\d{1,5}-\d{1,5}\.(?:\s|$)"),
    "the title is in quotation marks": re.compile(r"\)\. [\"“]"),
}
# The start of a full reference, its author list and year: "Hu, Z., and Du, X. (2019)."
AUTHORS_AND_YEAR = re.compile(r"[A-ZÀ-Ž][\w'’\-À-ž]+, [A-Z]\.[^\n]{0,200}?\((?:19|20)\d\d[a-z]?\)\.")
RECOMMENDED_TEXTS = "problem-authoring/recommended-texts.md"
VISIBLE_DOI = re.compile(r"<https?://(?:dx\.)?doi\.org/")
ARROW_LINK = re.compile(r"\[→\]\(")

# In the text: "(Au and Beck, 1999)", not "(Au and Beck 1999)". A capital followed by lowercase letters, so that a
# standard such as "(EN 1990)" is not taken for a citation.
IN_TEXT_WITHOUT_COMMA = re.compile(r"\([A-Z][a-zø'’-]+(?: et al\.| and [A-Z][a-zø'’-]+)? (?:19|20)\d\d[a-z]?\)")
LOWERCASE_EQUATION = re.compile(r"\bequation \d")


def pages():
    for path in sorted(DOCS.rglob("*.md")):
        relative = path.relative_to(DOCS).as_posix()
        if relative != "STYLE.md":  # its examples show the forms
            yield relative, path.read_text(encoding="utf-8").splitlines()


class TestDocsCitations(unittest.TestCase):
    def assert_none(self, found: list[str], rule: str):
        self.assertEqual(found, [], f"{rule} (see docs/STYLE.md):\n" + "\n".join(found))

    def test_full_references_follow_the_style(self):
        for rule, pattern in FULL_REFERENCE_CHECKS.items():
            found = [
                f"docs/{page}:{n}"
                for page, lines in pages()
                for n, line in enumerate(lines, 1)
                if REFERENCE.search(line) and pattern.search(line)
            ]
            with self.subTest(rule=rule):
                self.assert_none(found, f"In these references, {rule}")

    def test_links_follow_the_kind_of_page(self):
        found = []
        for page, lines in pages():
            for n, line in enumerate(lines, 1):
                if not REFERENCE.search(line):
                    continue
                if page in COPY_PAGES and ARROW_LINK.search(line):
                    found.append(f"docs/{page}:{n}: a page of citations to copy shows the DOI as <https://doi.org/...>")
                if page not in COPY_PAGES and VISIBLE_DOI.search(line):
                    found.append(f"docs/{page}:{n}: link the reference with [→](...)")
        self.assert_none(found, "These references use the wrong kind of link")

    def test_citations_in_the_text(self):
        found = []
        for page, lines in pages():
            for n, line in enumerate(lines, 1):
                for match in IN_TEXT_WITHOUT_COMMA.finditer(line):
                    found.append(f"docs/{page}:{n}: {match.group()} needs a comma before the year")
                for match in LOWERCASE_EQUATION.finditer(line):
                    found.append(f"docs/{page}:{n}: '{match.group()}' is capitalized, 'Equation'")
        self.assert_none(found, "These citations in the text don't follow the style")

    def test_every_reference_is_listed_in_the_recommended_texts(self):
        # The pages of citations to copy cite Brinkpy and its software, not the literature
        listed = (DOCS / RECOMMENDED_TEXTS).read_text(encoding="utf-8")
        found = [
            f"docs/{page}:{n}: {match.group()}"
            for page, lines in pages()
            if page != RECOMMENDED_TEXTS and page not in COPY_PAGES
            for n, line in enumerate(lines, 1)
            for match in AUTHORS_AND_YEAR.finditer(line)
            if match.group() not in listed
        ]
        self.assert_none(found, f"These references are not listed in docs/{RECOMMENDED_TEXTS}")

    def test_the_copy_pages_exist(self):
        # A renamed page would otherwise drop out of the exception without a word
        for page in COPY_PAGES:
            self.assertTrue((DOCS / page).is_file(), page)


if __name__ == "__main__":
    unittest.main()
