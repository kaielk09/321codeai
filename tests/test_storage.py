import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class JsonStorageTests(unittest.TestCase):
    def test_read_json_uses_default_for_missing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "missing.json"
            self.assertEqual(main.read_json(path, {"safe": True}), {"safe": True})

    def test_read_json_uses_default_for_malformed_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "broken.json"
            path.write_text("{broken", encoding="utf-8")
            self.assertEqual(main.read_json(path, []), [])

    def test_write_json_preserves_unicode_and_replaces_temp_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "data" / "config.json"
            with patch.object(main, "APP_DIR", root):
                main.write_json(target, {"greeting": "Zażółć gęślą jaźń"})
            self.assertEqual(
                json.loads(target.read_text(encoding="utf-8")),
                {"greeting": "Zażółć gęślą jaźń"},
            )
            self.assertFalse(target.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
