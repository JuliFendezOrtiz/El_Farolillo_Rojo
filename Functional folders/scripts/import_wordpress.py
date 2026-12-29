#!/usr/bin/env python3
"""Import latest WordPress articles and republish every catalogue entry through one template."""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

WP = "https://elfarolillorojo.com"
ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "Functional folders" / "content" / "posts"
ASSETS = ROOT / "Assets" / "posts"
CATALOG = ROOT / "Functional folders" / "content" / "posts.json"
TEMPLATE = ROOT / "Functional folders" / "templates" / "article.html"
MAX_IMAGE_BYTES = 12 * 1024 * 1024
ALLOWED_HOSTS = {"elfarolillorojo.com", "www.elfarolillorojo.com"}

def get_json(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ElFarolilloRojoBot/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"WordPress API failed after retries: {last}")

def checked_url(url):
    url = html.unescape(url.strip()).replace("\\/", "/")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Untrusted media URL: {url}")
    return urllib.parse.urlunparse(parsed._replace(fragment=""))

def safe_image_name(url):
    parsed = urllib.parse.urlparse(url)
    name = Path(parsed.path).name or "image"
    name = re.sub(r"[^A-Za-z0-9._-]", "-", name)
    if not Path(name).suffix:
        name += ".img"
    return name

def download_image(url, target):
    """Download a trusted image safely, validating MIME, size and image signature."""
    url = checked_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": "ElFarolilloRojoBot/1.0", "Accept": "image/*"})
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                mime = response.headers.get_content_type()
                if mime not in {"image/jpeg", "image/png", "image/webp", "image/gif", "image/avif"}:
                    raise ValueError(f"Unsupported image MIME {mime}: {url}")
                data = response.read(MAX_IMAGE_BYTES + 1)
                if not data or len(data) > MAX_IMAGE_BYTES:
                    raise ValueError(f"Empty or oversized image: {url}")
            signatures = (
                data[:3] == bytes((255, 216, 255)),
                data[:8] == bytes((137, 80, 78, 71, 13, 10, 26, 10)),
                data[:6] in (bytes((71, 73, 70, 56, 55, 97)), bytes((71, 73, 70, 56, 57, 97))),
                data[:4] == bytes((82, 73, 70, 70)) and data[8:12] == b"WEBP",
                data[4:12] in (b"ftypavif", b"ftypavis"),
            )
            if not any(signatures):
                raise ValueError(f"Image signature does not match an allowed format: {url}")
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_suffix(target.suffix + ".tmp")
            tmp.write_bytes(data)
            tmp.replace(target)
            return
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Image download failed after retries: {last_error}")

class ImageCollector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.urls = set()
        self.media_ids = set()

    @staticmethod
    def _srcset_urls(value):
        # WordPress image URLs do not contain unescaped commas in their paths.
        for item in (value or "").split(","):
            candidate = item.strip().split()
            if candidate:
                yield html.unescape(candidate[0])

    def handle_starttag(self, tag, attrs):
        self._collect(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self._collect(tag, attrs)

    def _collect(self, tag, attrs):
        if tag.lower() != "img":
            return
        values = {name.lower(): value for name, value in attrs if value is not None}
        for class_name in values.get("class", "").split():
            if class_name.startswith("wp-image-") and class_name[9:].isdigit():
                self.media_ids.add(class_name[9:])
        for key in ("src", "data-src", "data-lazy-src"):
            value = html.unescape(values.get(key, "")).strip()
            if value.startswith("https://"):
                self.urls.add(value)
        for key in ("srcset", "data-srcset"):
            for candidate in self._srcset_urls(values.get(key, "")):
                if candidate.startswith("https://"):
                    self.urls.add(candidate)

def featured_media_in_content(content, featured_media_id):
    """Return whether the body already contains the featured WordPress attachment."""
    if featured_media_id is None:
        return False
    parser = ImageCollector()
    parser.feed(content or "")
    return str(featured_media_id) in parser.media_ids

def image_urls(content, featured):
    parser = ImageCollector()
    parser.feed(content or "")
    urls = parser.urls
    if featured:
        urls.add(featured)
    return urls

def replace_media_urls(content, mapping):
    for remote, local in sorted(mapping.items(), key=lambda pair: len(pair[0]), reverse=True):
        content = content.replace(remote, local)
        content = content.replace(html.escape(remote, quote=True), local)
    content = re.sub(r'\s(?:data-src|data-lazy-src|data-srcset)="[^"]*"', "", content, flags=re.I)
    return content

def normalize_local_asset_paths(content):
    """Normalize every local asset URL in HTML attributes, including each srcset candidate."""
    content = html.unescape(content or "")

    def normalize_url(raw):
        raw = raw.strip()
        if raw.startswith("/assets/"):
            return "../../assets/" + raw[len("/assets/"):]
        if raw.startswith("../") and "assets/" in raw:
            prefix, remainder = raw.split("assets/", 1)
            if prefix and all(part == ".." for part in prefix.rstrip("/").split("/")):
                return "../../assets/" + remainder
        return raw

    class AttributeNormalizer(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.parts = []

        def _tag(self, tag, attrs, closing=False):
            if closing:
                self.parts.append(f"</{tag}>")
                return
            rendered = []
            for name, value in attrs:
                if value is None:
                    rendered.append(name)
                    continue
                if name.lower() == "srcset":
                    candidates = []
                    for item in value.split(","):
                        fields = item.strip().split()
                        if fields:
                            fields[0] = normalize_url(fields[0])
                            candidates.append(" ".join(fields))
                    value = ", ".join(candidates)
                elif name.lower() in {"src", "href", "poster"}:
                    value = normalize_url(value)
                rendered.append(name + '="' + html.escape(value, quote=True) + '"')
            self.parts.append("<" + tag + (" " + " ".join(rendered) if rendered else "") + ">")

        def handle_starttag(self, tag, attrs):
            self._tag(tag, attrs)

        def handle_startendtag(self, tag, attrs):
            self._tag(tag, attrs)
            self.parts[-1] = self.parts[-1][:-1] + " />"

        def handle_endtag(self, tag):
            self._tag(tag, (), closing=True)

        def handle_data(self, data):
            self.parts.append(data)

        def handle_entityref(self, name):
            self.parts.append("&" + name + ";")

        def handle_charref(self, name):
            self.parts.append("&#" + name + ";")

        def handle_comment(self, data):
            self.parts.append("<!--" + data + "-->")

        def handle_decl(self, decl):
            self.parts.append("<!" + decl + ">")

        def unknown_decl(self, data):
            self.parts.append("<![" + data + "]>")

    parser = AttributeNormalizer()
    parser.feed(content)
    parser.close()
    return "".join(parser.parts)

def localize_internal_links(content, permalink_to_slug):
    def replace(match):
        prefix, raw, suffix = match.groups()
        parsed = urllib.parse.urlparse(html.unescape(raw))
        if parsed.hostname not in ALLOWED_HOSTS:
            return match.group(0)
        canonical = (parsed.scheme + "://" + parsed.netloc + parsed.path).rstrip("/")
        slug = permalink_to_slug.get(html.unescape(raw).rstrip("/")) or permalink_to_slug.get(canonical)
        destination = "../../noticias/" + urllib.parse.quote(slug) + "/" if slug else "../../"
        return prefix + destination + suffix
    return re.sub(r'(\bhref=["\'])(https://[^"\']+)(["\'])', replace, content, flags=re.I)

def render_article(template, record):
    title = html.escape(re.sub(r"<[^>]+>", "", record["title"]))
    excerpt = html.escape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", record["excerpt"])).strip())
    category = html.escape(record["categories"][0]["name"] if record["categories"] else "Actualidad")
    date = html.escape((record.get("date") or "")[:10])
    author = html.escape(record.get("author") or "El Farolillo Rojo")
    featured_src = record.get("featured_image", "")
    if featured_src.startswith("/assets/"):
        featured_src = "../../assets/" + featured_src[len("/assets/"):]
    elif featured_src.startswith("../") and "assets/" in featured_src:
        prefix, remainder = featured_src.split("assets/", 1)
        if prefix and all(part == ".." for part in prefix.rstrip("/").split("/")):
            featured_src = "../../assets/" + remainder
    article_content = normalize_local_asset_paths(record.get("content", ""))
    show_featured = featured_src and not featured_media_in_content(
        article_content, record.get("featured_media_id")
    )
    featured = ('<img class="article-detail-image" src="' + html.escape(featured_src, quote=True) + '" alt="" fetchpriority="high">') if show_featured else ""
    replacements = {
        "{{TITLE}}": title, "{{EXCERPT}}": excerpt, "{{CATEGORY}}": category,
        "{{DATE}}": date, "{{AUTHOR}}": author, "{{FEATURED_IMAGE}}": featured,
        "{{CONTENT}}": article_content
    }
    page = template
    for key, value in replacements.items():
        page = page.replace(key, value)
    return normalize_local_asset_paths(page)

def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == data:
        return False
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    tmp.replace(path)
    return True

def main():
    if not TEMPLATE.exists():
        raise RuntimeError(f"Article template missing: {TEMPLATE}")
    summaries = get_json(WP + "/wp-json/wp/v2/posts?per_page=100&orderby=date&order=desc&_embed=1")
    if not isinstance(summaries, list):
        raise RuntimeError("WordPress posts endpoint returned an invalid response")
    details = [get_json(WP + f"/wp-json/wp/v2/posts/{int(item['id'])}?_embed=1") for item in summaries]
    permalink_to_slug = {}
    for post in details:
        slug = re.sub(r"[^a-z0-9-]", "-", post.get("slug", "").lower()).strip("-")
        if not slug:
            raise RuntimeError(f"Post {post.get('id')} has no safe slug")
        permalink_to_slug[(post.get("link") or "").rstrip("/")] = slug

    existing_catalog = json.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else []
    catalog_by_slug = {item["slug"]: item for item in existing_catalog if item.get("slug")}
    imported_ids = []
    image_count = 0
    for post in details:
        post_id = int(post["id"])
        slug = re.sub(r"[^a-z0-9-]", "-", post.get("slug", "").lower()).strip("-")
        media = post.get("_embedded", {}).get("wp:featuredmedia", [])
        featured_remote = media[0].get("source_url", "") if media else ""
        featured_media_id = media[0].get("id") if media else None
        raw_content = post.get("content", {}).get("rendered", "")
        mapping = {}
        for remote in sorted(image_urls(raw_content, featured_remote)):
            try:
                trusted_remote = checked_url(remote)
            except ValueError:
                print(f"Skipping untrusted embedded image URL: {remote}", file=sys.stderr)
                continue
            filename = safe_image_name(trusted_remote)
            target = ASSETS / str(post_id) / filename
            download_image(trusted_remote, target)
            mapping[remote] = "/assets/" + target.relative_to(ASSETS.parent).as_posix()
            image_count += 1
        content = normalize_local_asset_paths(replace_media_urls(raw_content, mapping))
        content = localize_internal_links(content, permalink_to_slug)
        terms = post.get("_embedded", {}).get("wp:term", [])
        categories = [term for group in terms for term in group if term.get("taxonomy") == "category"]
        record = {
            "id": post_id, "slug": slug, "title": post.get("title", {}).get("rendered", ""),
            "excerpt": post.get("excerpt", {}).get("rendered", ""), "date": post.get("date"),
            "modified": post.get("modified"), "author": post.get("_embedded", {}).get("author", [{}])[0].get("name", ""),
            "categories": [{"name": term.get("name", ""), "slug": term.get("slug", "")} for term in categories],
            "content": content, "featured_image": mapping.get(featured_remote, "") if featured_remote else "",
            "featured_media_id": featured_media_id, "source_id": post_id
        }
        write_atomic(CONTENT / f"{slug}.json", json.dumps(record, ensure_ascii=False, indent=2) + "\n")
        write_atomic(ROOT / "Articles" / slug / "index.html", render_article(TEMPLATE.read_text(encoding="utf-8"), record))
        catalog_by_slug[slug] = {key: record[key] for key in ("id", "slug", "title", "excerpt", "date", "modified", "author", "categories", "featured_image")}
        imported_ids.append(post_id)

    catalog = sorted(catalog_by_slug.values(), key=lambda item: item.get("date") or "", reverse=True)
    write_atomic(CATALOG, json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")
    all_pages = []
    for item in catalog:
        page_path = ROOT / "Articles" / item["slug"] / "index.html"
        record_path = CONTENT / f"{item['slug']}.json"
        if not record_path.is_file():
            raise RuntimeError(f"Article record missing for catalogue entry: {item['slug']}")
        record = json.loads(record_path.read_text(encoding="utf-8"))
        write_atomic(page_path, render_article(TEMPLATE.read_text(encoding="utf-8"), record))
        all_pages.append(f"noticias/{item['slug']}/index.html")
    manifest = {"posts_seen": len(catalog), "post_ids": [p["id"] for p in catalog], "slugs": [p["slug"] for p in catalog],
                "generated_pages": all_pages, "imported_ids": imported_ids, "images_downloaded": image_count}
    write_atomic(ROOT / "Functional folders" / "content" / "sync-manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(manifest, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"IMPORT FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
