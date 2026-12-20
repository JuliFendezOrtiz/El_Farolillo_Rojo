#!/usr/bin/env python3
"""Import the latest three WordPress posts into the static repository."""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

WP = "https://elfarolillorojo.com"
ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content" / "posts"
ASSETS = ROOT / "assets" / "posts"
CATALOG = ROOT / "content" / "posts.json"
MAX_IMAGE_BYTES = 12 * 1024 * 1024
ALLOWED_HOSTS = {"elfarolillorojo.com", "www.elfarolillorojo.com"}

def get_json(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent":"ElFarolilloRojoBot/1.0","Accept":"application/json"})
            with urllib.request.urlopen(req, timeout=25) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"WordPress API failed after retries: {last}")

def download_image(url, target):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Untrusted image URL: {url}")
    req = urllib.request.Request(url, headers={"User-Agent":"ElFarolilloRojoBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        mime = response.headers.get_content_type()
        if mime not in {"image/jpeg","image/png","image/webp","image/gif","image/avif"}:
            raise ValueError(f"Unsupported image MIME: {mime}")
        data = response.read(MAX_IMAGE_BYTES + 1)
        if len(data) > MAX_IMAGE_BYTES:
            raise ValueError(f"Image exceeds {MAX_IMAGE_BYTES} bytes")
        if not data:
            raise ValueError("Empty image response")
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(target)

def safe_image_name(url):
    parsed = urllib.parse.urlparse(url)
    name = Path(parsed.path).name or "image"
    name = re.sub(r"[^A-Za-z0-9._-]", "-", name)
    if not Path(name).suffix:
        name += ".img"
    return name

def main():
    CONTENT.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    posts = get_json(WP + "/wp-json/wp/v2/posts?per_page=3&orderby=date&order=desc&_embed=1")
    if not isinstance(posts, list):
        raise RuntimeError("WordPress did not return a post list")
    catalog = []
    changed = False
    for summary in posts:
        post_id = int(summary["id"])
        detail = get_json(WP + f"/wp-json/wp/v2/posts/{post_id}?_embed=1")
        slug = re.sub(r"[^a-z0-9-]", "-", detail.get("slug","")).strip("-")
        if not slug:
            raise RuntimeError(f"Post {post_id} has no safe slug")
        image_map = {}
        image_urls = set(re.findall(r'https://(?:www\.)?elfarillorojo\.com[^\\"\s<>]+', detail.get("content",{}).get("rendered","")))
        media = detail.get("_embedded",{}).get("wp:featuredmedia",[])
        if media and media[0].get("source_url"):
            image_urls.add(media[0]["source_url"])
        for url in sorted(image_urls):
            url = html.unescape(url).rstrip("),;")
            filename = safe_image_name(url)
            local = ASSETS / str(post_id) / filename
            download_image(url, local)
            image_map[url] = "/" + local.relative_to(ROOT).as_posix()
        content = detail.get("content",{}).get("rendered","")
        for remote, local in image_map.items():
            content = content.replace(remote, local)
        featured = ""
        if media and media[0].get("source_url"):
            featured = image_map.get(media[0]["source_url"], "")
        terms = detail.get("_embedded",{}).get("wp:term",[])
        categories = [term for group in terms for term in group if term.get("taxonomy") == "category"]
        record = {
            "id": post_id, "slug": slug, "title": detail.get("title",{}).get("rendered",""),
            "excerpt": detail.get("excerpt",{}).get("rendered",""),
            "date": detail.get("date"), "modified": detail.get("modified"),
            "author": detail.get("_embedded",{}).get("author",[{}])[0].get("name",""),
            "categories": [{"name": t.get("name"),"slug":t.get("slug")} for t in categories],
            "content": content, "featured_image": featured,
            "source": "wordpress", "source_id": post_id
        }
        target = CONTENT / f"{slug}.json"
        data = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
        if not target.exists() or target.read_text(encoding="utf-8") != data:
            tmp = target.with_suffix(".json.tmp")
            tmp.write_text(data, encoding="utf-8")
            tmp.replace(target)
            changed = True
        catalog.append({k: record[k] for k in ("id","slug","title","excerpt","date","modified","author","categories","featured_image")})
    catalog.sort(key=lambda item: item.get("date") or "", reverse=True)
    catalog_data = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    if not CATALOG.exists() or CATALOG.read_text(encoding="utf-8") != catalog_data:
        tmp = CATALOG.with_suffix(".json.tmp")
        tmp.write_text(catalog_data, encoding="utf-8")
        tmp.replace(CATALOG)
        changed = True
    print(json.dumps({"posts_seen":len(posts),"changed":changed,"slugs":[p["slug"] for p in catalog]}))
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"IMPORT FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
