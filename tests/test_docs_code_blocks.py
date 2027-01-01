"""
Python blocks in the docs have a copy button, so what a reader copies must run (docs/STYLE.md, "Formulas"). Every
```python block must be valid Python: code, an excerpt of a problem dictionary ("key": value entries meant to go
inside Problem()), or a notebook cell whose ! and % lines are commands. In code, no line may use a name that the block
assigns only further down, as when g is computed before the values it uses.
"""

import ast
import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

# A fenced Python block, also inside a list item (indented)
PYTHON_BLOCK = re.compile(r"^([ \t]*)```python\n(.*?)^\1```", re.S | re.M)


def blocks():
    """(page, line of the first code line, code without the list indentation) for every Python block."""
    for path in sorted(DOCS.rglob("*.md")):
        page = path.relative_to(DOCS).as_posix()
        if page == "STYLE.md":
            continue
        text = path.read_text(encoding="utf-8")
        for match in PYTHON_BLOCK.finditer(text):
            indent = match.group(1)
            lines = [line[len(indent):] if line.startswith(indent) else line for line in match.group(2).splitlines()]
            yield page, text[: match.start()].count("\n") + 2, "\n".join(lines)


def parse(code: str) -> tuple[str, ast.Module | None]:
    """The kind of block and its tree when it is code. Raises SyntaxError when it is none of the kinds."""
    lines = code.splitlines()
    if any(line.lstrip().startswith(("!", "%")) for line in lines):
        ast.parse("\n".join(line for line in lines if not line.lstrip().startswith(("!", "%"))))
        return "notebook cell", None
    try:
        return "code", ast.parse(code)
    except SyntaxError:
        ast.parse("{\n" + code + "\n}")  # A dictionary excerpt; raises SyntaxError if it isn't one either
        return "dictionary excerpt", None


def names_used_before_assigned(tree: ast.Module) -> list[tuple[int, list[str]]]:
    """(line, names) for each top-level statement that uses a name the block assigns only in a later statement."""
    first_assignment = {}
    for i, node in enumerate(tree.body):
        for sub in ast.walk(node):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                first_assignment.setdefault(sub.id, i)
            elif isinstance(sub, (ast.FunctionDef, ast.ClassDef)):
                first_assignment.setdefault(sub.name, i)
    found = []
    for i, node in enumerate(tree.body):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            continue  # A function body runs when it is called, not where it is defined
        used = {sub.id for sub in ast.walk(node) if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load)}
        late = sorted(name for name in used if first_assignment.get(name, -1) > i)
        if late:
            found.append((node.lineno, late))
    return found


class TestDocsCodeBlocks(unittest.TestCase):
    def test_python_blocks_are_valid_python(self):
        found = []
        for page, line, code in blocks():
            try:
                parse(code)
            except SyntaxError as e:
                found.append(f"docs/{page}:{line + (e.lineno or 1) - 1}: {e.msg}")
        self.assertEqual(found, [], "These Python blocks are not valid Python (see docs/STYLE.md):\n" + "\n".join(found))

    def test_names_are_assigned_before_they_are_used(self):
        found = []
        for page, line, code in blocks():
            try:
                kind, tree = parse(code)
            except SyntaxError:
                continue  # Reported by the test above
            if kind == "code":
                for lineno, names in names_used_before_assigned(tree):
                    found.append(f"docs/{page}:{line + lineno - 1}: uses {', '.join(names)} before the block assigns it")
        self.assertEqual(found, [], "In these Python blocks a line uses a name assigned further down:\n" + "\n".join(found))

    def test_the_checks_find_the_blocks(self):
        # A change in how the docs mark Python blocks would otherwise leave nothing to check
        kinds = {}
        for _, _, code in blocks():
            try:
                kind = parse(code)[0]
            except SyntaxError:
                continue  # Reported by the first test
            kinds[kind] = kinds.get(kind, 0) + 1
        self.assertGreater(kinds.get("code", 0), 20)
        self.assertGreater(kinds.get("dictionary excerpt", 0), 20)


if __name__ == "__main__":
    unittest.main()
