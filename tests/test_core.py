import json
import tempfile
import unittest
from pathlib import Path

import main


class CoreHelpersTests(unittest.TestCase):
    def test_collect_folder_sources_reads_nested_code_and_skips_build_dirs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "src").mkdir()
            (root / "node_modules").mkdir()
            (root / "src" / "app.py").write_text("print('hello')", encoding="utf-8")
            (root / "node_modules" / "ignored.js").write_text("secret", encoding="utf-8")
            result = main.collect_folder_sources(root, max_files=10, max_total_chars=5000)
            self.assertIn("src/app.py", result.replace("\\", "/"))
            self.assertIn("print('hello')", result)
            self.assertNotIn("ignored.js", result)

    def test_collect_folder_sources_obeys_file_limit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("a.py", "b.py", "c.py"):
                (root / name).write_text(name, encoding="utf-8")
            result = main.collect_folder_sources(root, max_files=2, max_total_chars=5000)
            self.assertEqual(result.count("--- PROJECT FILE:"), 2)

    def test_agent_proposal_accepts_safe_relative_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw = json.dumps({
                "summary": "add module",
                "files": [{"path": "src/new.py", "content": "print('ok')"}]
            })
            changes = main.parse_agent_proposal(raw, root, max_files=5)
            self.assertEqual(Path(changes[0]["path"]).as_posix(), "src/new.py")
            self.assertFalse(changes[0]["exists"])

    def test_agent_proposal_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = json.dumps({"files": [{"path": "../outside.py", "content": "bad"}]})
            with self.assertRaises(ValueError):
                main.parse_agent_proposal(raw, Path(temp), max_files=5)

    def test_agent_proposal_rejects_environment_files(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = json.dumps({"files": [{"path": ".env.local", "content": "TOKEN=x"}]})
            with self.assertRaises(ValueError):
                main.parse_agent_proposal(raw, Path(temp), max_files=5)

    def test_agent_proposal_rejects_too_many_files(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = json.dumps({"files": [
                {"path": "one.py", "content": "1"},
                {"path": "two.py", "content": "2"}
            ]})
            with self.assertRaises(ValueError):
                main.parse_agent_proposal(raw, Path(temp), max_files=1)

    def test_apply_agent_proposal_backups_overwritten_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "app.py"
            target.write_text("old", encoding="utf-8")
            changes = main.parse_agent_proposal(json.dumps({
                "files": [{"path": "app.py", "content": "new"}]
            }), root)
            count, backup = main.apply_agent_proposal(root, changes)
            self.assertEqual(count, 1)
            self.assertEqual(target.read_text(encoding="utf-8"), "new")
            self.assertIsNotNone(backup)
            self.assertEqual((backup / "app.py").read_text(encoding="utf-8"), "old")

    def test_parse_huggingface_file_link(self):
        repo, filename = main.parse_hf_link(
            "https://huggingface.co/example/model/blob/main/model-Q4_K_M.gguf"
        )
        self.assertEqual(repo, "example/model")
        self.assertEqual(filename, "model-Q4_K_M.gguf")

    def test_parse_huggingface_rejects_other_hosts(self):
        with self.assertRaises(ValueError):
            main.parse_hf_link("https://example.com/model")


    def test_project_language_detection_supports_multiple_ecosystems(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "main.py").write_text("print('ok')", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "App.tsx").write_text("export default 1", encoding="utf-8")
            (root / "src" / "mod.rs").write_text("fn main() {}", encoding="utf-8")
            (root / "src" / "script.lua").write_text("print('hello')", encoding="utf-8")
            result = main.detect_project_languages(root)
            self.assertEqual(result["Python"], 1)
            self.assertEqual(result["TypeScript"], 1)
            self.assertEqual(result["Rust"], 1)
            self.assertEqual(result["Lua"], 1)

    def test_system_profile_has_generic_fields(self):
        profile = main.detect_system_profile()
        for key in ("os", "architecture", "python", "cpu", "logical_cores", "gpu", "toolchains"):
            self.assertIn(key, profile)
        self.assertGreaterEqual(profile["logical_cores"], 1)



if __name__ == "__main__":
    unittest.main()
