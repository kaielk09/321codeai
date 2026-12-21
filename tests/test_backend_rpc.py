import tempfile
import unittest
from unittest import mock
from pathlib import Path

import backend_rpc


class NativeBackendBridgeTests(unittest.TestCase):
    def test_project_path_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(ValueError):
                backend_rpc._inside(root, "../outside.txt")

    def test_project_path_rejects_environment_and_git_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for value in (".env", ".env.local", ".git/config", "node_modules/pkg/file.js"):
                with self.subTest(path=value):
                    with self.assertRaises(ValueError):
                        backend_rpc._inside(root, value)

    def test_project_listing_skips_git_and_node_modules(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "src").mkdir()
            (root / ".git").mkdir()
            (root / "node_modules").mkdir()
            (root / "src" / "main.py").write_text("print('ok')", encoding="utf-8")
            (root / ".git" / "config").write_text("secret", encoding="utf-8")
            (root / "node_modules" / "ignored.js").write_text("ignored", encoding="utf-8")
            result = backend_rpc._project_files(root)
            self.assertEqual(result, ["src/main.py"])

    def test_models_without_provider_returns_local_library(self):
        saved = [{"name": "local-model", "path": "/models/local.gguf"}]
        with mock.patch("backend_rpc._config", return_value={}), \
             unittest.mock.patch("backend_rpc._read", return_value=saved), \
             unittest.mock.patch("api_catalog.search_models", side_effect=AssertionError("catalog should not be queried")):
            result = backend_rpc.dispatch({"action": "models"})
        self.assertEqual(result["models"], saved)

    def test_models_with_provider_searches_catalog(self):
        with unittest.mock.patch("backend_rpc._config", return_value={}), \
             unittest.mock.patch("api_catalog.search_models", return_value=[("Example", "example/model")]):
            result = backend_rpc.dispatch({"action": "models", "provider": "example"})
        self.assertEqual(result["models"], [{"label": "Example", "id": "example/model"}])

    def test_unknown_action_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Nieznana operacja"):
            backend_rpc.dispatch({"action": "does_not_exist"})


if __name__ == "__main__":
    unittest.main()
