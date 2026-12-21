#!/usr/bin/env python3
"""Build a local JSON catalogue from the public YouTube channel Videos page."""
from __future__ import annotations

import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

CHANNEL_VIDEOS_URL = "https://www.youtube.com/@el_farolillo_rojo/videos"
OUTPUT = Path("content/youtube-videos.json")
DEBUG_HTML = Path("youtube-videos-page.html")
MAX_VIDEOS = 15
VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input",
             "link", "meta", "param", "source", "track", "wbr"}


def fetch_page() -> str:
    request = urllib.request.Request(
        CHANNEL_VIDEOS_URL,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "es-ES,es;q=0.9,en;q=0.7",
        },
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        html = response.read().decode("utf-8", errors="replace")
        if response.status != 200:
            raise RuntimeError(f"YouTube devolvió HTTP {response.status}")
        return html


class VideoCardParser(HTMLParser):
    """Extract one video record from each ytLockupViewModelHost card."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.card: dict[str, str] | None = None
        self.title_depth: int | None = None
        self.badge_depth: int | None = None
        self.published_depth: int | None = None
        self.videos: list[dict[str, str]] = []

    @staticmethod
    def classes(attrs: dict[str, str]) -> set[str]:
        return set((attrs.get("class") or "").split())

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {key: value or "" for key, value in attrs_list}
        classes = self.classes(attrs)

        if self.card is None and tag == "div" and "ytLockupViewModelHost" in classes:
            self.card = {"id": "", "title": "", "url": "", "thumbnail": "",
                         "duration": "", "published": ""}
            for class_name in classes:
                if class_name.startswith("content-id-"):
                    self.card["id"] = class_name.removeprefix("content-id-")
                    break
            self.depth = 1
        elif self.card is not None:
            if tag not in VOID_TAGS:
                self.depth += 1

        if self.card is None:
            return

        if tag == "a" and "ytLockupMetadataViewModelTitle" in classes:
            self.card["url"] = attrs.get("href", "")
            self.title_depth = self.depth
            # The visible title is collected from the anchor text below.

        if tag == "h3" and attrs.get("title"):
            self.card["title"] = attrs["title"]

        if tag == "img":
            image_url = attrs.get("src") or attrs.get("data-src") or ""
            if image_url.startswith("https://i.ytimg.com/") and not self.card["thumbnail"]:
                self.card["thumbnail"] = image_url

        if tag == "span" and "ytBadgeShapeText" in classes:
            self.badge_depth = self.depth
            self.card["duration"] = ""

        if tag == "span" and "ytContentMetadataViewModelMetadataTextLastPart" in classes:
            self.published_depth = self.depth
            self.card["published"] = ""

    def handle_data(self, data: str) -> None:
        if self.card is None:
            return
        if self.title_depth is not None:
            self.card["title"] += data
        if self.badge_depth is not None:
            self.card["duration"] += data
        if self.published_depth is not None:
            self.card["published"] += data

    def handle_endtag(self, tag: str) -> None:
        if self.card is None:
            return
        if tag == "a" and self.title_depth is not None:
            self.title_depth = None
        if tag == "span":
            if self.badge_depth is not None:
                self.badge_depth = None
            if self.published_depth is not None:
                self.published_depth = None

        self.depth -= 1
        if self.depth <= 0:
            self.finish_card()

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def finish_card(self) -> None:
        if self.card is None:
            return
        card = self.card
        href = card.get("url", "")
        match = re.search(r"(?:\?|&)v=([A-Za-z0-9_-]{11})(?:&|$)", href)
        video_id = card.get("id") or (match.group(1) if match else "")
        title = re.sub(r"\s+", " ", card.get("title", "")).strip()
        if VIDEO_ID_RE.fullmatch(video_id) and title:
            card["id"] = video_id
            card["url"] = f"https://www.youtube.com/watch?v={video_id}"
            card["thumbnail"] = (
                card.get("thumbnail")
                or f"https://i.ytimg.com/vi/{video_id}/hq720.jpg"
            )
            for field in ("duration", "published"):
                card[field] = re.sub(r"\s+", " ", card.get(field, "")).strip()
            self.videos.append(card)
        self.card = None
        self.depth = 0
        self.title_depth = self.badge_depth = self.published_depth = None


def extract_videos(html: str) -> list[dict[str, str]]:
    parser = VideoCardParser()
    parser.feed(html)
    parser.close()

    unique: list[dict[str, str]] = []
    seen: set[str] = set()
    for video in parser.videos:
        if video["id"] in seen:
            continue
        seen.add(video["id"])
        unique.append(video)
        if len(unique) >= MAX_VIDEOS:
            break
    return unique


def sync() -> list[dict[str, str]]:
    html = fetch_page()
    # Preserve the exact response used by the parser for GitHub Actions debugging.
    DEBUG_HTML.write_text(html, encoding="utf-8")
    print(f"HTML de depuración guardado: {DEBUG_HTML} ({len(html):,} caracteres).")
    videos = extract_videos(html)
    print(
        f"Página /videos: {len(html):,} caracteres; "
        f"{len(videos)} vídeos únicos extraídos (máximo {MAX_VIDEOS})."
    )
    if not videos:
        raise RuntimeError(
            "YouTube no ha devuelto tarjetas reconocibles. "
            "Se conserva el JSON anterior para no vaciar el feed."
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(videos, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"JSON actualizado: {OUTPUT} ({len(videos)} vídeos).")
    return videos


if __name__ == "__main__":
    sync()
