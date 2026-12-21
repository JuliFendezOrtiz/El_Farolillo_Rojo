#!/usr/bin/env python3
"""Fail the build unless local post data, generated pages and downloaded images agree."""
import json
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "content/posts.json").read_text(encoding="utf-8"))
manifest = json.loads((ROOT / "content/sync-manifest.json").read_text(encoding="utf-8"))
assert len(catalog) == 3, f"Expected 3 posts, got {len(catalog)}"
assert manifest["posts_seen"] == 3 and len(manifest["generated_pages"]) == 3
assert [p["id"] for p in catalog] == manifest["post_ids"]
for post in catalog:
    slug = post["slug"]
    record_path = ROOT / "content/posts" / f"{slug}.json"
    page_path = ROOT / "noticias" / slug / "index.html"
    assert record_path.is_file(), f"Missing JSON article {record_path}"
    assert page_path.is_file(), f"Missing static article page {page_path}"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    page = page_path.read_text(encoding="utf-8")
    assert str(record["id"]) in page or record["title"] in page
    assert "{{" not in page, f"Unrendered template token in {page_path}"
    assert len(re.sub(r"<[^>]+>", "", record["content"]).strip()) > 30, f"Article {slug} has no body"
    image_refs = re.findall(r'<(?:img|source)[^>]+(?:src|srcset)="([^"]+)', page, flags=re.I)
    for ref in image_refs:
        first = ref.split(",")[0].strip().split(" ")[0]
        if first.startswith("../../"):
            local = (page_path.parent / first).resolve()
            assert local.is_file(), f"Missing local image {first} in {page_path}"
        elif first.startswith("/"):
            assert (ROOT / first.lstrip("/")).is_file(), f"Missing local image {first} in {page_path}"
        assert "elfarillorojo.com/wp-" not in first, f"Remote WordPress image left in {page_path}: {first}"
    assert "https://elfarillorojo.com/" not in page, f"WordPress URL remains in article page {page_path}"
    featured_media_id = record.get("featured_media_id")
    if featured_media_id is not None:
        body_has_featured = re.search(
            r'class="[^"]*\\bwp-image-' + str(int(featured_media_id)) + r'\\b',
            record.get("content", ""), flags=re.I
        ) is not None
        if body_has_featured:
            assert 'class="article-detail-image"' not in page, (
                f"Featured attachment {featured_media_id} is duplicated in {page_path}"
            )
assert len(manifest["generated_pages"]) == 3
print(f"Validated {len(catalog)} local articles and {manifest['images_downloaded']} downloaded image references.")
