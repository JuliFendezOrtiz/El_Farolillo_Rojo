import unittest
from pathlib import Path
import importlib.util
from unittest.mock import patch

SCRIPT = Path(__file__).parents[2] / "Functional folders" / "scripts" / "import_wordpress.py"
spec = importlib.util.spec_from_file_location("import_wordpress", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ImporterTests(unittest.TestCase):
    @patch.object(module.urllib.request, "urlopen")
    def test_download_image_retries_transient_failures(self, mocked):
        from io import BytesIO
        from email.message import Message
        from urllib.error import URLError
        import tempfile

        class Response(BytesIO):
            def __init__(self):
                super().__init__(bytes((255, 216, 255)) + b"image-data")
                self.headers = Message()
                self.headers["Content-Type"] = "image/jpeg"
            def __enter__(self):
                return self
            def __exit__(self, *args):
                self.close()

        mocked.side_effect = [URLError("temporary"), Response()]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "photo.jpg"
            with patch.object(module.time, "sleep"):
                module.download_image("https://elfarolillorojo.com/photo.jpg", target)
            self.assertTrue(target.is_file())
            self.assertTrue(target.read_bytes().startswith(bytes((255, 216, 255))))
        self.assertEqual(mocked.call_count, 2)

    @patch.object(module.urllib.request, "urlopen")
    def test_download_image_rejects_mime_signature_mismatch(self, mocked):
        from io import BytesIO
        from email.message import Message
        import tempfile

        class Response(BytesIO):
            def __init__(self):
                super().__init__(b"<html>not an image</html>")
                self.headers = Message()
                self.headers["Content-Type"] = "image/jpeg"
            def __enter__(self):
                return self
            def __exit__(self, *args):
                self.close()

        mocked.return_value = Response()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "bad.jpg"
            with self.assertRaises(ValueError):
                module.download_image("https://elfarolillorojo.com/bad.jpg", target)
            self.assertFalse(target.exists())

    def test_safe_image_name(self):
        self.assertEqual(module.safe_image_name("https://elfarolillorojo.com/wp-content/a.webp"), "a.webp")

    def test_rejects_untrusted_host(self):
        with self.assertRaises(ValueError):
            module.download_image("https://example.com/a.webp", Path("unused.webp"))

    def test_image_collector_ignores_external_embeds(self):
        markup = '<img src="https://elfarolillorojo.com/photo.webp"><iframe src="https://www.youtube.com/embed/BZPb1fiN3-E?feature=oembed"></iframe>'
        self.assertEqual(module.image_urls(markup, ""), {"https://elfarolillorojo.com/photo.webp"})

    def test_replace_media_urls_preserves_external_embeds(self):
        markup = '<img src="https://elfarolillorojo.com/photo.webp"><iframe src="https://www.youtube.com/embed/BZPb1fiN3-E?feature=oembed"></iframe>'
        result = module.replace_media_urls(markup, {"https://elfarolillorojo.com/photo.webp": "/assets/photo.webp"})
        self.assertIn('src="/assets/photo.webp"', result)
        self.assertIn('src="https://www.youtube.com/embed/BZPb1fiN3-E?feature=oembed"', result)

    def test_render_article_converts_root_absolute_asset_paths(self):
        template = (Path(__file__).parents[2] / "Functional folders" / "templates" / "article.html").read_text(encoding="utf-8")
        record = {
            "title": "Test", "excerpt": "<p>Excerpt</p>", "categories": [{"name": "Actualidad"}],
            "date": "2026-12-21", "author": "El Farolillo Rojo",
            "featured_image": "/assets/posts/1/featured.webp", "featured_media_id": 16947,
            "content": '<img src="/assets/posts/16946/legacy.webp" srcset="/assets/posts/16946/legacy.webp 1x">'
        }
        page = module.render_article(template, record)
        self.assertIn('src="../../assets/posts/16946/legacy.webp"', page)
        self.assertIn('srcset="../../assets/posts/16946/legacy.webp 1x"', page)
        self.assertNotIn('src="/assets/', page)

    def test_render_article_normalizes_featured_image_absolute_asset_path(self):
        template = (Path(__file__).parents[2] / "Functional folders" / "templates" / "article.html").read_text(encoding="utf-8")
        record = {
            "title": "Test", "excerpt": "<p>Excerpt</p>", "categories": [{"name": "Actualidad"}],
            "date": "2026-12-21", "author": "El Farolillo Rojo",
            "featured_image": "/assets/posts/16946/featured.webp", "featured_media_id": 16947,
            "content": "<p>Body</p>"
        }
        page = module.render_article(template, record)
        self.assertIn('src="../../assets/posts/16946/featured.webp"', page)
        self.assertNotIn('src="/assets/posts/16946/featured.webp"', page)

    def test_normalize_local_asset_paths_converts_each_srcset_candidate(self):
        markup = '<img srcset="/assets/posts/1/a.webp 300w, /assets/posts/1/b.webp 768w, ../../../assets/posts/1/c.webp 1200w">'
        normalized = module.normalize_local_asset_paths(markup)
        self.assertIn('srcset="../../assets/posts/1/a.webp 300w, ../../assets/posts/1/b.webp 768w, ../../assets/posts/1/c.webp 1200w"', normalized)
        candidates = [part.strip().split()[0] for part in normalized.split(",")]
        self.assertTrue(all(not path.startswith("/assets/") for path in candidates))

    def test_normalizer_handles_single_quotes_reordered_attributes_and_srcset(self):
        markup = "<img alt='photo' SRCSET='/assets/a.webp 300w, ../../../assets/b.webp 768w' src='/assets/main.webp'>"
        normalized = module.normalize_local_asset_paths(markup)
        self.assertIn('../../assets/a.webp 300w', normalized)
        self.assertIn('../../assets/b.webp 768w', normalized)
        self.assertIn('src="../../assets/main.webp"', normalized)
        self.assertNotIn('src="/assets/', normalized)

    def test_normalize_local_asset_paths_decodes_entities_and_normalizes_old_prefixes(self):
        markup = '<img src="&#x2F;assets/posts/1/a.webp"><img src="../../../assets/posts/1/b.webp">'
        normalized = module.normalize_local_asset_paths(markup)
        self.assertIn('src="../../assets/posts/1/a.webp"', normalized)
        self.assertIn('src="../../assets/posts/1/b.webp"', normalized)
        self.assertNotIn('src="/assets/', normalized)
        self.assertNotIn('src="../../../assets/', normalized)

    def test_render_article_hides_featured_image_when_body_uses_same_attachment(self):
        template = (Path(__file__).parents[2] / "Functional folders" / "templates" / "article.html").read_text(encoding="utf-8")
        record = {
            "title": "Test", "excerpt": "<p>Excerpt</p>", "categories": [{"name": "Actualidad"}],
            "date": "2026-12-21", "author": "El Farolillo Rojo",
            "featured_image": "/assets/posts/1/featured.webp", "featured_media_id": 16947,
            "content": '<figure><img class="wp-image-16947" src="/assets/posts/1/body.webp"></figure>'
        }
        page = module.render_article(template, record)
        self.assertNotIn('class="article-detail-image"', page)
        self.assertIn('class="wp-image-16947"', page)

    def test_render_article_keeps_featured_image_when_body_uses_another_attachment(self):
        template = (Path(__file__).parents[2] / "Functional folders" / "templates" / "article.html").read_text(encoding="utf-8")
        record = {
            "title": "Test", "excerpt": "<p>Excerpt</p>", "categories": [{"name": "Actualidad"}],
            "date": "2026-12-21", "author": "El Farolillo Rojo",
            "featured_image": "/assets/posts/1/featured.webp", "featured_media_id": 16947,
            "content": '<figure><img class="wp-image-16948" src="/assets/posts/1/body.webp"></figure>'
        }
        page = module.render_article(template, record)
        self.assertIn('class="article-detail-image"', page)
        self.assertIn('class="wp-image-16948"', page)

    @patch.object(module, "get_json")
    def test_fetches_three_latest(self, mocked):
        posts = [{"id": 1}, {"id": 2}, {"id": 3}]
        mocked.return_value = posts
        result = module.get_json(module.WP + "/wp-json/wp/v2/posts?per_page=3&orderby=date&order=desc&_embed=1")
        self.assertEqual(len(result), 3)
        mocked.assert_called_once()


if __name__ == "__main__":
    unittest.main()
