#!/usr/bin/env python3
"""Sync up to 15 long-form YouTube videos into a static JSON catalogue.

The RSS feed is preferred for fresh metadata. The public channel /videos page
is also scanned because the RSS feed only exposes a small recent window and
Shorts can occupy most of that window. Only standard /watch videos are kept.
"""
from __future__ import annotations

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

HANDLE = "@el_farolillo_rojo"
CHANNEL_URL = "https://youtube.com/@el_farolillo_rojo?si=FEa5LUnDubAn7LpE"
CHANNEL_VIDEOS_URL = f"https://www.youtube.com/{HANDLE}/videos"
RSS_TEMPLATE = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
OUTPUT = Path("content/youtube-videos.json")
MAX_VIDEOS = 15
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
    "yt": "http://www.youtube.com/xml/schemas/2015",
}


def get(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; ElFarolilloRojoRSS/1.0)"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def resolve_channel_id(page: bytes) -> str:
    text = page.decode("utf-8", errors="ignore")
    patterns = (
        r'"(?:channelId|externalId|browseId)"\s*:\s*"(UC[\w-]{22})"',
        r'\\\"(?:channelId|externalId|browseId)\\\"\s*:\s*\\\"(UC[\w-]{22})',
        r'<meta[^>]+itemprop=["\']channelId["\'][^>]+content=["\'](UC[\w-]{22})',
        r'https?://www\.youtube\.com/channel/(UC[\w-]{22})',
        r'"channelUrl"\s*:\s*"https://www\.youtube\.com/channel/(UC[\w-]{22})"',
    )
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    raise RuntimeError(
        f"No se pudo resolver el ID del canal desde {CHANNEL_URL}. "
        "Comprueba el identificador público configurado en scripts/sync_youtube_rss.py."
    )


def extract_json_object(text: str, start: int) -> dict[str, Any] | None:
    """Decode one balanced JSON object, respecting braces inside strings."""
    opening = text.find("{", start)
    if opening < 0:
        return None
    depth = 0
    in_string = False
    escaped = False
    for index in range(opening, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                try:
                    value = json.loads(text[opening:index + 1])
                    return value if isinstance(value, dict) else None
                except json.JSONDecodeError:
                    return None
    return None

def text_value(value: Any) -> str:
    if isinstance(value, dict):
        if isinstance(value.get("simpleText"), str):
            return value["simpleText"]
        runs = value.get("runs")
        if isinstance(runs, list):
            return "".join(run.get("text", "") for run in runs if isinstance(run, dict))
    return ""


def collect_video_renderers(value: Any, found: list[dict[str, Any]]) -> None:
    """Collect long-form video cards from both search and channel-grid layouts.

    The channel /videos tab normally uses gridVideoRenderer (often nested in
    richItemRenderer), not videoRenderer. Shorts use a separate renderer and
    therefore are not included.
    """
    if isinstance(value, dict):
        for renderer_key in ("videoRenderer", "gridVideoRenderer"):
            renderer = value.get(renderer_key)
            if isinstance(renderer, dict):
                found.append(renderer)
        for child in value.values():
            collect_video_renderers(child, found)
    elif isinstance(value, list):
        for child in value:
            collect_video_renderers(child, found)


def channel_page_videos() -> list[dict[str, str]]:
    """Read public long-form cards from the channel Videos tab.

    YouTube changes its bootstrap data often, so try renderer JSON and then
    explicit /watch links in the returned HTML. Never admit /shorts links.
    """
    page = get(CHANNEL_VIDEOS_URL).decode("utf-8", errors="ignore")
    renderers: list[dict[str, Any]] = []

    match = re.search(r"ytInitialData\s*=", page)
    if match:
        data = extract_json_object(page, match.end())
        if data:
            collect_video_renderers(data, renderers)

    videos: list[dict[str, str]] = []
    seen: set[str] = set()

    def add_video(video_id: str, title: str = "", thumbnail: str = "", published: str = "") -> None:
        if not re.fullmatch(r"[\w-]{11}", video_id) or video_id in seen:
            return
        seen.add(video_id)
        videos.append({
            "id": video_id,
            "title": title or "Vídeo de YouTube",
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "published": published,
            "thumbnail": thumbnail or f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
        })

    for renderer in renderers:
        video_id = renderer.get("videoId", "")
        if not isinstance(video_id, str):
            continue
        thumbnails = renderer.get("thumbnail", {}).get("thumbnails", [])
        thumbnail = thumbnails[-1].get("url", "") if thumbnails else ""
        add_video(
            video_id,
            text_value(renderer.get("title")),
            thumbnail,
            text_value(renderer.get("publishedTimeText")),
        )

    # Fallback for server-rendered /watch cards where the bootstrap format differs.
    if len(videos) < 6:
        for match in re.finditer(r'href=["\']([^"\']*/watch\?v=([\w-]{11})[^"\']*)["\']', page):
            href, video_id = match.groups()
            title = ""
            # Recover a nearby aria-label/title when one is present.
            left = page[max(0, match.start() - 700):match.start()]
            labels = re.findall(r'(?:aria-label|title)=["\']([^"\']+)["\']', left, re.IGNORECASE)
            if labels:
                title = re.sub(r"\s+", " ", labels[-1]).strip()
            add_video(video_id, title)

    print(
        f"Pestaña /videos: HTML={len(page)} caracteres, "
        f"renderers={len(renderers)}, vídeos únicos={len(videos)}."
    )
    return videos


def rss_videos(channel_id: str) -> list[dict[str, str]]:
    root = ET.fromstring(get(RSS_TEMPLATE.format(channel_id=channel_id)))
    videos: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", NS):
        video_id = entry.findtext("yt:videoId", default="", namespaces=NS)
        link = entry.find("atom:link[@rel='alternate']", NS)
        video_url = link.attrib.get("href", "") if link is not None else ""
        if not video_id or not video_url.startswith("https://www.youtube.com/watch"):
            if video_id:
                print(f"Vídeo omitido por URL no larga ({video_id}): {video_url or 'sin URL'}")
            continue
        title = entry.findtext("atom:title", default="Vídeo de YouTube", namespaces=NS)
        published = entry.findtext("atom:published", default="", namespaces=NS)
        group = entry.find("media:group", NS)
        thumbnail = ""
        if group is not None:
            thumb = group.find("media:thumbnail", NS)
            if thumb is not None:
                thumbnail = thumb.attrib.get("url", "")
        if not thumbnail:
            thumbnail = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
        videos.append({
            "id": video_id,
            "title": title,
            "url": video_url,
            "published": published,
            "thumbnail": thumbnail,
        })
    return videos


def sync() -> list[dict[str, str]]:
    channel_id = resolve_channel_id(get(CHANNEL_URL))
    videos: list[dict[str, str]] = []
    seen: set[str] = set()

    # RSS entries carry precise publication timestamps, so keep them first.
    for source_name, source in (
        ("RSS", lambda: rss_videos(channel_id)),
        ("pestaña /videos", channel_page_videos),
    ):
        try:
            candidates = source()
            added = 0
            for video in candidates:
                video_id = video["id"]
                video_url = video["url"]
                if video_id in seen or not video_url.startswith("https://www.youtube.com/watch"):
                    continue
                seen.add(video_id)
                videos.append(video)
                added += 1
                if len(videos) >= MAX_VIDEOS:
                    break
            print(f"{source_name}: {added} vídeos largos añadidos.")
        except Exception as error:
            print(f"Aviso: no se pudo consultar {source_name}: {error}")

    if len(videos) < 6:
        print(
            f"Aviso: solo se han encontrado {len(videos)} vídeos largos. "
            "Se guardarán todos los disponibles; no se inventarán entradas."
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(videos[:MAX_VIDEOS], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Sincronizados {len(videos[:MAX_VIDEOS])} vídeos largos del canal {channel_id}.")
    return videos[:MAX_VIDEOS]


if __name__ == "__main__":
    sync()
