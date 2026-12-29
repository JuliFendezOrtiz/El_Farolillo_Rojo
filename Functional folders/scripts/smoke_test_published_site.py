#!/usr/bin/env python3
"""HTTP smoke tests for the actual GitHub Pages deployment."""
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

BASE = os.environ.get("PUBLISHED_URL", "").strip()
if not BASE:
    raise SystemExit("PUBLISHED_URL is required (use deploy-pages page_url output).")
if not BASE.endswith("/"):
    BASE += "/"


def fetch(path: str) -> tuple[str, str]:
    url = urljoin(BASE, path)
    last_error = None
    for attempt in range(1, 4):
        try:
            request = Request(url, headers={"User-Agent": "El-Farolillo-Rojo-Pages-Smoke-Test/1.0"})
            with urlopen(request, timeout=30) as response:
                if response.status != 200:
                    raise AssertionError(f"{url} returned HTTP {response.status}")
                content_type = response.headers.get("Content-Type", "")
                body = response.read().decode("utf-8", errors="replace")
                return content_type, body
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(attempt * 5)
    raise AssertionError(f"Could not fetch {url}: {last_error}")


content_type, home = fetch("")
if "text/html" not in content_type.lower():
    raise AssertionError(f"Homepage is not HTML (Content-Type: {content_type}).")
for marker in ("El Farolillo Rojo — Periódico digital de ciclismo", 'id="main-nav"', 'id="contenido"'):
    if marker not in home:
        raise AssertionError(f"Published homepage is missing expected marker: {marker}")
if "Organización del repositorio" in home or "El_Farolillo_Rojo" in home:
    raise AssertionError("The repository README was published instead of the website homepage.")

for route in ("comunidad/", "cicloturismo/", "tienda/"):
    route_type, body = fetch(route)
    if "text/html" not in route_type.lower() or "<html" not in body.lower():
        raise AssertionError(f"Public route {route} did not return an HTML page.")
    if "main-nav" not in body:
        raise AssertionError(f"Public route {route} is missing the site navigation.")

_, catalogue = fetch("content/posts.json")
posts = json.loads(catalogue)
if not isinstance(posts, list) or not posts:
    raise AssertionError("Published posts.json is empty or has an invalid format.")
slug = posts[0].get("slug")
if not slug:
    raise AssertionError("The first published post has no slug.")
_, article = fetch(f"noticias/{slug}/")
if "<html" not in article.lower() or "article" not in article.lower():
    raise AssertionError(f"Article route noticias/{slug}/ did not return an article page.")

_, css = fetch("styles.css")
if not css.strip():
    raise AssertionError("Published styles.css is empty.")
print(f"Published site smoke test passed: {BASE}; home, 3 navigation routes, article noticias/{slug}/ and shared CSS.")
