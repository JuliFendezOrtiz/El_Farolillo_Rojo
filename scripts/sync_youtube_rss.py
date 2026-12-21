#!/usr/bin/env python3
"""Sync the channel's long-form YouTube watch URLs into a static JSON catalogue.

The public channel RSS feed is used directly. Only standard /watch URLs are
included; Shorts URLs are excluded. No API key or YouTube Data API quota needed.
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


def sync() -> list[dict[str, str]]:
    channel_id = resolve_channel_id(get(CHANNEL_URL))
    root = ET.fromstring(get(RSS_TEMPLATE.format(channel_id=channel_id)))
    videos: list[dict[str, str]] = []

    for entry in root.findall("atom:entry", NS):
        video_id = entry.findtext("yt:videoId", default="", namespaces=NS)
        link = entry.find("atom:link[@rel='alternate']", NS)
        video_url = link.attrib.get("href", "") if link is not None else ""

        # Keep standard YouTube watch pages and discard /shorts/ URLs.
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

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(videos[:15], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Sincronizados {min(len(videos), 15)} vídeos largos del canal {channel_id}.")
    return videos[:15]


if __name__ == "__main__":
    sync()
