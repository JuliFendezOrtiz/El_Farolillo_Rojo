import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "clean_published_root.py"
spec = importlib.util.spec_from_file_location("clean_published_root", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CleanPublishedRootTests(unittest.TestCase):
    def test_removes_manifest_files_and_preserves_source_and_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            (root / "assets" / "old.png").write_bytes(b"image")
            (root / "index.html").write_text("generated", encoding="utf-8")
            (root / "README.md").write_text("docs", encoding="utf-8")
            (root / "Pages").mkdir()
            (root / "Pages" / "index.html").write_text("source", encoding="utf-8")
            (root / "Functional folders").mkdir()
            (root / "Functional folders" / "content.json").write_text("{}", encoding="utf-8")
            (root / ".pages-build-manifest.json").write_text(
                json.dumps(["assets/old.png", "index.html"]), encoding="utf-8"
            )

            removed = module.clean_generated_root(root)

            self.assertEqual(set(removed), {"assets/old.png", "index.html"})
            self.assertFalse((root / "assets" / "old.png").exists())
            self.assertFalse((root / "index.html").exists())
            self.assertFalse((root / ".pages-build-manifest.json").exists())
            self.assertTrue((root / "README.md").is_file())
            self.assertTrue((root / "Pages" / "index.html").is_file())
            self.assertTrue((root / "Functional folders" / "content.json").is_file())

    def test_rejects_traversal_and_protected_source_paths(self):
        for entry in ("../README.md", "Pages/index.html", ".github/workflows/pages.yml"):
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / ".pages-build-manifest.json").write_text(json.dumps([entry]), encoding="utf-8")
                with self.assertRaises(ValueError):
                    module.clean_generated_root(root)
                self.assertTrue((root / ".pages-build-manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
