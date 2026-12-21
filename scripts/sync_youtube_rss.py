#!/usr/bin/env python3
"""Build the local YouTube video catalogue using the official YouTube Data API v3."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta
from pathlib import Path
from typing import Any

API_BASE = "https://youtube.googleapis.com/youtube/v3"
CHANNEL_HANDLE = "@el_farolillo_rojo"
OUTPUT = Path("content/youtube-videos.json")
MAX_VIDEOS = 15
# Shorts are not explicitly identified by the Data API. This duration threshold
# excludes videos up to three minutes as a practical approximation.
MIN_DURATION_SECONDS = 181
VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def api_get(resource: str, **params: str) -> dict[str, Any]:
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Falta el secreto YOUTUBE_API_KEY en GitHub Actions "
            "(Settings > Secrets and variables > Actions)."
        )
    query = urllib.parse.urlencode({**params, "key": api_key})
    request = urllib.request.Request(
        f"{API_BASE}/{resource}?{query}",
        headers={"Accept": "application/json", "User-Agent": "ElFarolilloRojo/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"YouTube API devolvió HTTP {error.code}: {detail[:1200]}") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"No se pudo conectar con YouTube API: {error}") from error
    if not isinstance(payload, dict):
        raise RuntimeError("Respuesta inesperada de YouTube API.")
    return payload


def iso_duration_seconds(value: str) -> int:
    match = re.fullmatch(
        r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or ""
    )
    if not match:
        return 0
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def channel_uploads_playlist() -> str:
    data = api_get("channels", part="contentDetails", forHandle=CHANNEL_HANDLE)
    items = data.get("items") or []
    if not items:
        raise RuntimeError(f"No se ha encontrado el canal {CHANNEL_HANDLE}.")
    playlist_id = (
        items[0].get("contentDetails", {})
        .get("relatedPlaylists", {})
        .get("uploads", "")
    )
    if not playlist_id:
        raise RuntimeError("La API no ha devuelto la playlist de subidas del canal.")
    return playlist_id


def fetch_uploads(playlist_id: str) -> list[dict[str, Any]]:
    data = api_get(
        "playlistItems",
        part="snippet,contentDetails",
        playlistId=playlist_id,
        maxResults="50",
    )
    return data.get("items") or []


def fetch_durations(video_ids: list[str]) -> dict[str, int]:
    if not video_ids:
        return {}
    data = api_get("videos", part="contentDetails", id=",".join(video_ids[:50]))
    return {
        item.get("id", ""): iso_duration_seconds(
            item.get("contentDetails", {}).get("duration", "")
        )
        for item in data.get("items", [])
    }


def thumbnail_for(snippet: dict[str, Any], video_id: str) -> str:
    thumbnails = snippet.get("thumbnails") or {}
    for size in ("maxres", "standard", "high", "medium", "default"):
        url = (thumbnails.get(size) or {}).get("url")
        if url:
            return url
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def sync() -> list[dict[str, str]]:
    playlist_id = channel_uploads_playlist()
    uploads = fetch_uploads(playlist_id)

    candidates: list[tuple[str, dict[str, Any]]] = []
    for item in uploads:
        snippet = item.get("snippet") or {}
        video_id = (item.get("contentDetails") or {}).get("videoId")
        title = (snippet.get("title") or "").strip()
        if video_id and VIDEO_ID_RE.fullmatch(video_id) and title:
            candidates.append((video_id, snippet))

    durations = fetch_durations([video_id for video_id, _ in candidates])
    videos: list[dict[str, str]] = []
    for video_id, snippet in candidates:
        duration = durations.get(video_id, 0)
        if duration < MIN_DURATION_SECONDS:
            continue
        videos.append({
            "id": video_id,
            "title": snippet.get("title", "").strip(),
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "published": snippet.get("publishedAt", ""),
            "thumbnail": thumbnail_for(snippet, video_id),
        })
        if len(videos) >= MAX_VIDEOS:
            break

    if not videos:
        raise RuntimeError(
            "La API respondió, pero no se encontraron vídeos que superen "
            f"{MIN_DURATION_SECONDS - 1} segundos. Se conserva el JSON anterior."
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Playlist consultada correctamente: {len(uploads)} elementos recibidos; "
        f"{len(videos)} vídeos incluidos en {OUTPUT}."
    )
    print(
        "Nota: la API no identifica Shorts mediante un campo específico; "
        f"se aplica un filtro aproximado de duración >= {MIN_DURATION_SECONDS} segundos."
    )
    return videos


if __name__ == "__main__":
    sync()
