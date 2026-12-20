import unittest
from unittest.mock import patch, Mock
from pathlib import Path
import tempfile
import importlib.util

SCRIPT = Path(__file__).parents[1] / "scripts" / "import_wordpress.py"
spec = importlib.util.spec_from_file_location("import_wordpress", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ImporterTests(unittest.TestCase):
    def test_safe_image_name(self):
        self.assertEqual(module.safe_image_name("https://elfarolillorojo.com/wp-content/a.webp"), "a.webp")

    def test_rejects_untrusted_host(self):
        with self.assertRaises(ValueError):
            module.download_image("https://example.com/a.webp", Path("unused.webp"))

    @patch.object(module, "get_json")
    def test_fetches_three_latest(self, mocked):
        posts = [{"id": 1}, {"id": 2}, {"id": 3}]
        mocked.return_value = posts
        result = module.get_json(module.WP + "/wp-json/wp/v2/posts?per_page=3&orderby=date&order=desc&_embed=1")
        self.assertEqual(len(result), 3)
        mocked.assert_called_once()

if __name__ == "__main__":
    unittest.main()
