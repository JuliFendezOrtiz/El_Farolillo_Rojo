#!/usr/bin/env python3
"""Validate the built static site and every local HTML resource reference."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
PROJECT_PREFIX = "El_Farolillo_Rojo/"


class Resources(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []

    def handle_starttag(self, tag, attrs):
        values = {key.lower(): value for key, value in attrs if value}
        for key in ("href", "src", "poster"):
            if values.get(key):
                self.urls.append(values[key])
        if values.get("srcset"):
            for candidate in values["srcset"].split(","):
                fields = candidate.strip().split()
                if fields:
                    self.urls.append(fields[0])


def fail(message):
    raise AssertionError(message)


def resolve_local(page: Path, raw: str):
    raw = unquote(raw.strip())
    if not raw or raw.startswith(("#", "data:")):
        return None
    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path:
        return None
    if path.startswith("/"):
        relative = path.lstrip("/")
        if relative.startswith(PROJECT_PREFIX):
            relative = relative[len(PROJECT_PREFIX):]
        target = DIST / relative
    else:
        target = page.parent / path
    if path.endswith("/"):
        target = target / "index.html"
    return target.resolve()


def main():
    if not DIST.is_dir():
        fail("dist/ is missing; run build_site.py first.")
    html_files = sorted(DIST.rglob("*.html"))
    if not html_files:
        fail("The build produced no HTML pages.")
    required = ("index.html", "comunidad/index.html", "cicloturismo/index.html", "tienda/index.html")
    for relative in required:
        if not (DIST / relative).is_file():
            fail(f"Required public route is missing: {relative}")

    checked = 0
    missing = []
    for page in html_files:
        parser = Resources()
        parser.feed(page.read_text(encoding="utf-8"))
        parser.close()
        for raw in parser.urls:
            target = resolve_local(page, raw)
            if target is None:
                continue
            if DIST.resolve() not in target.parents and target != DIST.resolve():
                missing.append(f"{page.relative_to(DIST)} -> {raw} (escapes dist)")
            elif not target.is_file():
                missing.append(f"{page.relative_to(DIST)} -> {raw}")
            else:
                checked += 1
    if missing:
        fail("Broken local HTML resources:\n" + "\n".join(missing[:100]))
    for relative in ("content/posts.json", "content/youtube-videos.json", "data/cicloturismo-espana.json"):
        if not (DIST / relative).is_file():
            fail(f"Published data catalogue is missing: {relative}")
    article_pages = list((DIST / "noticias").glob("*/index.html"))
    if not article_pages:
        fail("No generated article pages were published.")
    if not (DIST / "assets").is_dir():
        fail("Published assets directory is missing.")
    if any((DIST / folder).exists() for folder in ("Pages", "Articles", "Assets", "Functional folders")):
        fail("Source-only folders leaked into the public build.")
    print(f"Validated build: {len(html_files)} HTML pages, {len(article_pages)} articles, {checked} local resource references.")


if __name__ == "__main__":
    main()
