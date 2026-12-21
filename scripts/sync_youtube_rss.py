#!/usr/bin/env python3
"""Sync public YouTube videos longer than 60 seconds into a static JSON catalogue.

The channel RSS feed provides video metadata but not duration, so each candidate's
public watch page is inspected for its lengthSeconds metadata. No API key or
YouTube Data API quota is required.
"""
from __future__ import annotations

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HANDLE = "@el_farolillo_rojo"
CHANNEL_URL = "https://youtube.com/@el_farolillo_rojo?si=FEa5LUnDubAn7LpE"
RSS_TEMPLATE = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
MIN_DURATION_SECONDS = 60
MAX_RSS_ENTRIES = 15
OUTPUT = Path("content/youtube-videos.json")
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


def get_duration_seconds(video_id: str) -> int:
    """Read the public watch-page duration metadata; fail closed if unavailable."""
    page = get(f"https://www.youtube.com/watch?v={video_id}").decode(
        "utf-8", errors="ignore"
    )
    match = re.search(r'"lengthSeconds"\s*:\s*"(\d+)"', page)
    if not match:
        match = re.search(r'\\\"lengthSeconds\\\"\s*:\s*\\\"(\d+)', page)
    if not match:
        raise ValueError(f"YouTube no ha facilitado la duración de {video_id}")
    return int(match.group(1))


def sync() -> list[dict[str, str | int]]:
    channel_id = resolve_channel_id(get(CHANNEL_URL))
    root = ET.fromstring(get(RSS_TEMPLATE.format(channel_id=channel_id)))
    videos: list[dict[str, str | int]] = []
    candidates = root.findall("atom:entry", NS)[:MAX_RSS_ENTRIES]

    for entry in candidates:
        video_id = entry.findtext("yt:videoId", default="", namespaces=NS)
        if not video_id:
            continue

        try:
            duration = get_duration_seconds(video_id)
        except Exception as error:
            # Exclude videos whose duration cannot be verified: never show
            # Shorts or unknown-length uploads in this long-form video feed.
            print(f"Vídeo omitido ({video_id}): {error}")
            continue

        if duration <= MIN_DURATION_SECONDS:
            print(f"Vídeo corto omitido ({video_id}): {duration} segundos.")
            continue

        title = entry.findtext("atom:title", default="Vídeo de YouTube", namespaces=NS)
        published = entry.findtext("atom:published", default="", namespaces=NS)
        link = entry.find("atom:link[@rel='alternate']", NS)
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
            "url": link.attrib.get("href", f"https://www.youtube.com/watch?v={video_id}") if link is not None else f"https://www.youtube.com/watch?v={video_id}",
            "published": published,
            "thumbnail": thumbnail,
            "duration_seconds": duration,
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Sincronizados {len(videos)} vídeos de más de "
        f"{MIN_DURATION_SECONDS} segundos del canal {channel_id}."
    )
    return videos


if __name__ == "__main__":
    sync()
