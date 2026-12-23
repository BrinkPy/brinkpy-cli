import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from brinkpy.utils import utilities


class SafeWriteJsonTests(unittest.TestCase):
    def test_writes_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.json"
            utilities.safe_write_json({"a": 1}, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"a": 1})
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_writes_without_o_directory_and_reports_no_error(self):
        # Windows has no os.O_DIRECTORY, so the directory fsync must be skipped there.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.json"
            with mock.patch.object(utilities, "os", wraps=os) as fake_os, mock.patch.object(
                utilities.console, "print"
            ) as printed:
                del fake_os.O_DIRECTORY
                utilities.safe_write_json({"b": 2}, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"b": 2})
            printed.assert_not_called()


if __name__ == "__main__":
    unittest.main()
