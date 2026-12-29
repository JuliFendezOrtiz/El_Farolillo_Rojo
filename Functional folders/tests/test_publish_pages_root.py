import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "publish_pages_root.py"
spec = importlib.util.spec_from_file_location("publish_pages_root", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PublishPagesRootTests(unittest.TestCase):
    def test_copies_public_build_and_preserves_source_and_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dist = root / "dist"
            (dist / "comunidad").mkdir(parents=True)
            (dist / "index.html").write_text("<h1>web</h1>", encoding="utf-8")
            (dist / "comunidad" / "index.html").write_text("<h1>comunidad</h1>", encoding="utf-8")
            (root / "README.md").write_text("# source docs", encoding="utf-8")
            (root / "Pages").mkdir()
            (root / "Pages" / "index.html").write_text("<h1>source</h1>", encoding="utf-8")

            written = module.sync_public_root(root, dist)

            self.assertEqual(written, ["comunidad/index.html", "index.html"])
            self.assertEqual((root / "index.html").read_text(encoding="utf-8"), "<h1>web</h1>")
            self.assertEqual((root / "comunidad/index.html").read_text(encoding="utf-8"), "<h1>comunidad</h1>")
            self.assertEqual((root / "README.md").read_text(encoding="utf-8"), "# source docs")
            self.assertEqual((root / "Pages" / "index.html").read_text(encoding="utf-8"), "<h1>source</h1>")

    def test_removes_only_stale_files_owned_by_previous_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dist = root / "dist"
            dist.mkdir()
            (root / "old-public-file.js").write_text("old", encoding="utf-8")
            (root / "README.md").write_text("keep", encoding="utf-8")
            (root / ".pages-build-manifest.json").write_text(
                json.dumps(["old-public-file.js"]), encoding="utf-8"
            )
            (dist / "index.html").write_text("new", encoding="utf-8")

            module.sync_public_root(root, dist)

            self.assertFalse((root / "old-public-file.js").exists())
            self.assertTrue((root / "README.md").exists())
            self.assertTrue((root / "index.html").exists())

    def test_refuses_manifest_paths_into_source_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dist = root / "dist"
            dist.mkdir()
            (root / "Pages").mkdir()
            (root / "Pages" / "index.html").write_text("source", encoding="utf-8")
            (root / ".pages-build-manifest.json").write_text(
                json.dumps(["Pages/index.html"]), encoding="utf-8"
            )
            (dist / "index.html").write_text("public", encoding="utf-8")

            with self.assertRaises(ValueError):
                module.sync_public_root(root, dist)
            self.assertEqual((root / "Pages" / "index.html").read_text(encoding="utf-8"), "source")


if __name__ == "__main__":
    unittest.main()
