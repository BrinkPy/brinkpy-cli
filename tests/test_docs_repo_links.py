"""
Links from the docs and the README to files in this repository on GitHub, such as the packaged example problems,
must point to files that exist. The docs build checks links between pages but not links to other sites, so renaming
an example would otherwise break its links without a warning.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# A link to a file or folder of this repository's main branch, as in
# https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FootingBearingCapacity.py
REPO_LINK = re.compile(r"https://github\.com/BrinkPy/brinkpy-cli/(?:blob|tree|raw)/main/([^)\s\"'<>#?]+)")


def sources():
    yield from sorted(DOCS.rglob("*.md"))
    yield ROOT / "README.md"


class TestDocsRepoLinks(unittest.TestCase):
    def test_links_to_the_repository_point_to_existing_files(self):
        found = []
        for path in sources():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for match in REPO_LINK.finditer(line):
                    if not (ROOT / match.group(1)).exists():
                        found.append(f"{path.relative_to(ROOT).as_posix()}:{n}: {match.group(1)}")
        self.assertEqual(found, [], "These links point to files that are not in the repository:\n" + "\n".join(found))

    def test_every_packaged_example_is_linked_from_the_examples_table(self):
        examples = DOCS / "examples.md"
        linked = set(REPO_LINK.findall(examples.read_text(encoding="utf-8")))
        missing = [
            path.name
            for path in sorted((ROOT / "brinkpy" / "examples" / "problems").glob("*.py"))
            if path.relative_to(ROOT).as_posix() not in linked
        ]
        self.assertEqual(missing, [], "These packaged examples have no link in docs/examples.md:\n" + "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
