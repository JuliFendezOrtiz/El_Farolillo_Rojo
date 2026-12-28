#!/usr/bin/env python3
"""Validate the full editorial contract: catalogue, shared template, published pages and local assets."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "content/posts.json").read_text(encoding="utf-8"))
manifest = json.loads((ROOT / "content/sync-manifest.json").read_text(encoding="utf-8"))
template = (ROOT / "templates/article.html").read_text(encoding="utf-8")
required_template_tokens = ("{{TITLE}}", "{{EXCERPT}}", "{{CATEGORY}}", "{{DATE}}", "{{AUTHOR}}", "{{FEATURED_IMAGE}}", "{{CONTENT}}")
for token in required_template_tokens:
    assert token in template, f"Shared article template missing token {token}"

def text_only(value):
    return re.sub(r"<[^>]+>", "", value or "").strip()

assert catalog, "Article catalogue is empty"
slugs = [post["slug"] for post in catalog]
assert len(slugs) == len(set(slugs)), "Duplicate article slugs in catalogue"
assert set(slugs) == set(manifest["slugs"]), "Manifest slugs do not match complete article catalogue"
assert len(manifest["generated_pages"]) == len(catalog), "Manifest does not list every generated article page"
assert set(manifest["generated_pages"]) == {f"noticias/{slug}/index.html" for slug in slugs}
assert [post["id"] for post in catalog] == manifest["post_ids"]

for post in catalog:
    slug = post["slug"]
    record_path = ROOT / "content/posts" / f"{slug}.json"
    page_path = ROOT / "noticias" / slug / "index.html"
    assert record_path.is_file(), f"Missing JSON article record: {record_path}"
    assert page_path.is_file(), f"Missing static article page: {page_path}"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    page = page_path.read_text(encoding="utf-8")
    assert record["slug"] == slug and record["title"] == post["title"], f"Catalogue/record mismatch for {slug}"
    assert text_only(record.get("content", "")), f"Article {slug} has no editorial body"
    assert "class=\"site-header\"" in page and "class=\"site-footer\"" in page
    assert "class=\"article-detail-header\"" in page
    assert "class=\"article-body\"" in page
    assert not any(token in page for token in required_template_tokens), f"Unrendered template token in {page_path}"
    assert text_only(record["title"]) in page
    assert "class=\"newsletter-band\"" in page, f"Newsletter block missing in {slug}"
    assert "class=\"footer-nav\"" in page
    assert "class=\"menu-toggle\"" in page and 'id="main-nav"' in page

    refs = re.findall(r'<(?:img|source)[^>]+(?:src|srcset)=["\']([^"\']+)', page, flags=re.I)
    for ref in refs:
        for candidate in ref.split(","):
            first = candidate.strip().split()[0]
            if first.startswith("../../"):
                local = (page_path.parent / first).resolve()
                assert local.is_file(), f"Missing local image {first} in {page_path}"
            elif first.startswith("/assets/"):
                raise AssertionError(f"Root-absolute asset path is not GitHub Pages safe: {first} in {page_path}")
            assert "elfarillorojo.com/wp-" not in first, f"Remote WordPress upload left in {page_path}: {first}"
    assert "https://elfarillorojo.com/" not in page, f"WordPress URL remains in article page {page_path}"

print(f"Validated {len(catalog)} articles against the shared editorial template and {manifest.get('images_downloaded', 0)} newly downloaded image references.")
