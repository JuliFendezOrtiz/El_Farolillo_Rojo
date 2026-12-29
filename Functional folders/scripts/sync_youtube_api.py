#!/usr/bin/env python3
"""Sincroniza el catálogo de vídeos usando exclusivamente YouTube Data API v3.

No consulta feeds RSS ni extrae HTML de YouTube. Requiere YOUTUBE_API_KEY.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

YOUTUBE_DATA_API_BASE = "https://youtube.googleapis.com/youtube/v3"
YOUTUBE_CHANNEL_HANDLE = "@el_farolillo_rojo"
ROOT = Path(__file__).resolve().parents[2]
OUTPUT_JSON = ROOT / "Functional folders" / "content" / "youtube-videos.json"
MAX_VIDEOS = 15
# YouTube Data API v3 no expone un indicador fiable para clasificar Shorts.
# Se excluyen vídeos de hasta 180 segundos como aproximación explícita.
MIN_VIDEO_DURATION_SECONDS = 181
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def youtube_api_get(resource: str, **params: str) -> dict[str, Any]:
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Falta YOUTUBE_API_KEY. Configúrala en GitHub > Settings > "
            "Secrets and variables > Actions. Esta sincronización usa "
            "exclusivamente YouTube Data API v3."
        )

    query = urllib.parse.urlencode({**params, "key": api_key})
    request = urllib.request.Request(
        f"{YOUTUBE_DATA_API_BASE}/{resource}?{query}",
        headers={
            "Accept": "application/json",
            "User-Agent": "ElFarolilloRojo-YouTubeDataAPI/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        if error.code == 403:
            raise RuntimeError(
                "YouTube Data API v3 ha rechazado la clave (HTTP 403). "
                "Comprueba en Google Cloud que YouTube Data API v3 está "
                "habilitada en el mismo proyecto de YOUTUBE_API_KEY y que "
                "las restricciones de la clave permiten esta API. "
                f"Respuesta de Google: {detail[:1200]}"
            ) from error
        raise RuntimeError(
            f"YouTube Data API v3 devolvió HTTP {error.code}: {detail[:1200]}"
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(
            f"No se pudo conectar con YouTube Data API v3: {error}"
        ) from error

    if not isinstance(payload, dict):
        raise RuntimeError("YouTube Data API v3 devolvió una respuesta inesperada.")
    return payload


def duration_to_seconds(value: str) -> int:
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value or "")
    if not match:
        return 0
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def get_uploads_playlist_id() -> str:
    data = youtube_api_get(
        "channels",
        part="contentDetails",
        forHandle=YOUTUBE_CHANNEL_HANDLE,
    )
    items = data.get("items") or []
    if not items:
        raise RuntimeError(
            f"YouTube Data API v3 no encontró el canal {YOUTUBE_CHANNEL_HANDLE}."
        )

    playlist_id = (
        items[0].get("contentDetails", {})
        .get("relatedPlaylists", {})
        .get("uploads", "")
    )
    if not playlist_id:
        raise RuntimeError(
            "YouTube Data API v3 no devolvió la playlist de subidas del canal."
        )
    return playlist_id


def get_channel_uploads(playlist_id: str) -> list[dict[str, Any]]:
    data = youtube_api_get(
        "playlistItems",
        part="snippet,contentDetails",
        playlistId=playlist_id,
        maxResults="50",
    )
    return data.get("items") or []


def get_video_durations(video_ids: list[str]) -> dict[str, int]:
    if not video_ids:
        return {}
    data = youtube_api_get(
        "videos",
        part="contentDetails",
        id=",".join(video_ids[:50]),
    )
    return {
        item.get("id", ""): duration_to_seconds(
            item.get("contentDetails", {}).get("duration", "")
        )
        for item in data.get("items", [])
    }


def select_thumbnail(snippet: dict[str, Any], video_id: str) -> str:
    thumbnails = snippet.get("thumbnails") or {}
    for size in ("maxres", "standard", "high", "medium", "default"):
        url = (thumbnails.get(size) or {}).get("url")
        if url:
            return url
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def sync_youtube_videos() -> list[dict[str, str]]:
    playlist_id = get_uploads_playlist_id()
    uploads = get_channel_uploads(playlist_id)

    candidates: list[tuple[str, dict[str, Any]]] = []
    for item in uploads:
        snippet = item.get("snippet") or {}
        video_id = (item.get("contentDetails") or {}).get("videoId")
        title = (snippet.get("title") or "").strip()
        if video_id and VIDEO_ID_PATTERN.fullmatch(video_id) and title:
            candidates.append((video_id, snippet))

    durations = get_video_durations([video_id for video_id, _ in candidates])
    videos: list[dict[str, str]] = []
    for video_id, snippet in candidates:
        if durations.get(video_id, 0) < MIN_VIDEO_DURATION_SECONDS:
            continue
        videos.append({
            "id": video_id,
            "title": snippet.get("title", "").strip(),
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "published": snippet.get("publishedAt", ""),
            "thumbnail": select_thumbnail(snippet, video_id),
        })
        if len(videos) >= MAX_VIDEOS:
            break

    if not videos:
        raise RuntimeError(
            "YouTube Data API v3 respondió, pero no se encontraron vídeos "
            f"con duración mínima de {MIN_VIDEO_DURATION_SECONDS} segundos. "
            "No se modifica el JSON existente."
        )

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(
        json.dumps(videos, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        "Sincronización completada mediante YouTube Data API v3: "
        f"{len(uploads)} elementos recibidos y {len(videos)} vídeos guardados "
        f"en {OUTPUT_JSON}."
    )
    print(
        "Filtro aplicado: duración mínima de "
        f"{MIN_VIDEO_DURATION_SECONDS} segundos. La API no identifica Shorts "
        "con un campo específico; este filtro es una aproximación por duración."
    )
    return videos


if __name__ == "__main__":
    sync_youtube_videos()
