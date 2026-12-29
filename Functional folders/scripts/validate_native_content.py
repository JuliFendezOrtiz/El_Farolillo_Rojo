#!/usr/bin/env python3
"""Validate the full native article catalogue, rendered HTML and every local asset reference."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "Functional folders/content/posts.json"
MANIFEST_PATH = ROOT / "Functional folders/content/sync-manifest.json"
TEMPLATE_PATH = ROOT / "Functional folders/templates/article.html"
REQUIRED_TEMPLATE_TOKENS = (
    "{{TITLE}}", "{{EXCERPT}}", "{{CATEGORY}}", "{{DATE}}",
    "{{AUTHOR}}", "{{FEATURED_IMAGE}}", "{{CONTENT}}",
)


def fail(message):
    raise AssertionError(message)


def text_only(value):
    return re.sub(r"<[^>]+>", "", value or "").strip()


class ResourceParser(HTMLParser):
    """Extract resource URLs without depending on HTML attribute ordering or quote style."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.resources = []
        self.tags = set()

    def handle_starttag(self, tag, attrs):
        self._collect(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self._collect(tag, attrs)

    def _collect(self, tag, attrs):
        tag = tag.lower()
        self.tags.add(tag)
        values = {name.lower(): value for name, value in attrs if value is not None}
        for name in ("src", "href", "poster", "data-src", "data-lazy-src"):
            if values.get(name):
                self.resources.append((tag, name, values[name]))
        for name in ("srcset", "data-srcset"):
            if values.get(name):
                for item in values[name].split(","):
                    fields = item.strip().split()
                    if fields:
                        self.resources.append((tag, name, fields[0]))


def validate():
    if not CATALOG_PATH.is_file():
        fail("Article catalogue is missing: Functional folders/content/posts.json")
    if not MANIFEST_PATH.is_file():
        fail("Sync manifest is missing: Functional folders/content/sync-manifest.json")
    if not TEMPLATE_PATH.is_file():
        fail("Shared article template is missing: Functional folders/templates/article.html")

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    for token in REQUIRED_TEMPLATE_TOKENS:
        if token not in template:
            fail(f"Shared article template missing token {token}")
    if not isinstance(catalog, list) or not catalog:
        fail("Article catalogue must be a non-empty JSON list")

    slugs = []
    for index, post in enumerate(catalog):
        if not isinstance(post, dict):
            fail(f"Catalogue entry {index} is not an object")
        slug = post.get("slug")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            fail(f"Catalogue entry {index} has an unsafe or missing slug: {slug!r}")
        slugs.append(slug)
        for key in ("id", "title", "date"):
            if key not in post or post[key] in (None, ""):
                fail(f"Catalogue entry {slug} is missing required field {key}")
        if not isinstance(post.get("categories", []), list):
            fail(f"Catalogue entry {slug} has invalid categories")
    if len(slugs) != len(set(slugs)):
        fail("Duplicate article slugs in catalogue")

    manifest_slugs = manifest.get("slugs")
    generated = manifest.get("generated_pages")
    post_ids = manifest.get("post_ids")
    if manifest_slugs != slugs:
        fail("Manifest slugs do not match complete article catalogue")
    expected_pages = [f"noticias/{slug}/index.html" for slug in slugs]
    if generated != expected_pages:
        fail("Manifest generated_pages does not match the ordered article catalogue")
    if post_ids != [post["id"] for post in catalog]:
        fail("Manifest post_ids do not match article catalogue")
    if manifest.get("posts_seen") != len(catalog):
        fail("Manifest posts_seen does not match article catalogue size")

    checked_resources = 0
    for post in catalog:
        slug = post["slug"]
        record_path = ROOT / "Functional folders/content/posts" / f"{slug}.json"
        page_path = ROOT / "Articles" / slug / "index.html"
        if not record_path.is_file():
            fail(f"Missing JSON article record: {record_path.relative_to(ROOT)}")
        if not page_path.is_file():
            fail(f"Missing static article page: {page_path.relative_to(ROOT)}")

        record = json.loads(record_path.read_text(encoding="utf-8"))
        page = page_path.read_text(encoding="utf-8")
        if record.get("slug") != slug or record.get("title") != post.get("title"):
            fail(f"Catalogue/record mismatch for {slug}")
        if not text_only(record.get("content", "")):
            fail(f"Article {slug} has no editorial body")
        if text_only(record.get("title", "")) not in page:
            fail(f"Rendered page title missing for {slug}")

        required_fragments = (
            'class="site-header"', 'class="site-footer"', 'class="article-detail-header"',
            'class="article-body"', 'class="newsletter-band"', 'class="footer-nav"',
            'class="menu-toggle"', 'id="main-nav"',
        )
        for fragment in required_fragments:
            if fragment not in page:
                fail(f"Required rendered fragment {fragment} missing in {slug}")
        for token in REQUIRED_TEMPLATE_TOKENS:
            if token in page:
                fail(f"Unrendered template token {token} in {slug}")

        parser = ResourceParser()
        parser.feed(page)
        parser.close()
        for tag, attribute, raw_url in parser.resources:
            url = unquote(raw_url.strip())
            if url.startswith("/assets/"):
                fail(f"Root-absolute asset path in {slug}: {url}")
            if url.startswith(("http://", "https://", "//")):
                if "elfarolillorojo.com/wp-" in url:
                    fail(f"Remote WordPress upload remains in {slug}: {url}")
                continue
            if url.startswith("data:") or url.startswith("#") or not url:
                continue
            if url.startswith("../../assets/"):
                resolved = (ROOT / "Assets" / url[len("../../assets/"):].split("?", 1)[0].split("#", 1)[0]).resolve()
                if ROOT.resolve() not in resolved.parents:
                    fail(f"Asset path escapes repository in {slug}: {url}")
                if not resolved.is_file():
                    fail(f"Missing local asset in {slug}: {url}")
                checked_resources += 1
        if "https://elfarolillorojo.com/" in page:
            fail(f"WordPress canonical URL remains in article page {slug}")

    print(
        f"Validated {len(catalog)} articles, {checked_resources} local asset references, "
        f"and {manifest.get('images_downloaded', 0)} newly downloaded image references."
    )


if __name__ == "__main__":
    validate()
