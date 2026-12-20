#!/usr/bin/env python3
"""Refresh the static homepage feed from WordPress and YouTube Data API."""
from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "content.json"
WP_API_URL = os.getenv("WP_API_URL", "https://elfarolillorojo.com").rstrip("/")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "").strip()
YOUTUBE_HANDLE = os.getenv("YOUTUBE_HANDLE", "el_farolillo_rojo").strip().lstrip("@")
POST_LIMIT = 100
MIN_LONG_VIDEO_SECONDS = 180


def get_json(url: str) -> tuple[object, dict[str, str]]:
    request = Request(url, headers={"User-Agent": "ElFarolilloRojoContentBot/1.0", "Accept": "application/json"})
    with urlopen(request, timeout=35) as response:
        payload = json.loads(response.read().decode("utf-8"))
        headers = {key.lower(): value for key, value in response.headers.items()}
        return payload, headers


def strip_html(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def fetch_posts() -> list[dict]:
    params = urlencode({"per_page": POST_LIMIT, "page": 1, "orderby": "date", "order": "desc", "_embed": 1})
    payload, _ = get_json(f"{WP_API_URL}/wp-json/wp/v2/posts?{params}")
    if not isinstance(payload, list):
        raise RuntimeError("The WordPress posts endpoint did not return a list.")

    posts = []
    for item in payload:
        embedded = item.get("_embedded", {}) or {}
        media = (embedded.get("wp:featuredmedia") or [{}])[0]
        sizes = media.get("media_details", {}).get("sizes", {}) or {}
        image = (sizes.get("large") or sizes.get("medium_large") or {}).get("source_url") or media.get("source_url", "")
        terms = embedded.get("wp:term") or []
        category = "Actualidad"
        for term_group in terms:
            for term in term_group:
                if term.get("taxonomy") == "category":
                    category = term.get("name") or category
                    break
            if category != "Actualidad":
                break

        posts.append({
            "id": item.get("id"),
            "title": strip_html((item.get("title") or {}).get("rendered", "")),
            "excerpt": strip_html((item.get("excerpt") or {}).get("rendered", ""))[:260],
            "url": item.get("link", ""),
            "date": item.get("date_gmt") or item.get("date"),
            "image": image,
            "category": category,
        })
    return posts


def iso_duration_seconds(value: str) -> int:
    match = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", value or "")
    if not match:
        return 0
    days, hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def format_duration(seconds: int) -> str:
    minutes = seconds // 60
    if minutes >= 60:
        return f"{minutes // 60} h {minutes % 60:02d} min"
    return f"{minutes} min"


def youtube_get(endpoint: str, params: dict) -> dict:
    query = dict(params)
    query["key"] = YOUTUBE_API_KEY
    payload, _ = get_json("https://www.googleapis.com/youtube/v3/" + endpoint + "?" + urlencode(query))
    if not isinstance(payload, dict):
        raise RuntimeError("Unexpected YouTube API response.")
    if "error" in payload:
        raise RuntimeError(payload["error"].get("message", "YouTube API error"))
    return payload


def fetch_long_videos() -> list[dict]:
    if not YOUTUBE_API_KEY:
        print("YOUTUBE_API_KEY is not configured; leaving videos empty.")
        return []

    channel_data = youtube_get("channels", {"part": "id", "forHandle": YOUTUBE_HANDLE})
    channels = channel_data.get("items") or []
    if not channels:
        raise RuntimeError(f"No YouTube channel found for handle @{YOUTUBE_HANDLE}.")
    channel_id = channels[0]["id"]

    search_data = youtube_get("search", {
        "part": "id",
        "channelId": channel_id,
        "type": "video",
        "order": "date",
        "maxResults": 50,
    })
    video_ids = [item.get("id", {}).get("videoId") for item in search_data.get("items", [])]
    video_ids = [video_id for video_id in video_ids if video_id]
    if not video_ids:
        return []

    details = youtube_get("videos", {
        "part": "snippet,contentDetails",
        "id": ",".join(video_ids),
        "maxResults": 50,
    })
    videos = []
    for item in details.get("items", []):
        duration = iso_duration_seconds(item.get("contentDetails", {}).get("duration", ""))
        if duration <= MIN_LONG_VIDEO_SECONDS:
            continue
        snippet = item.get("snippet", {})
        thumbnails = snippet.get("thumbnails", {})
        thumbnail = (thumbnails.get("high") or thumbnails.get("medium") or thumbnails.get("default") or {}).get("url", "")
        video_id = item.get("id", "")
        videos.append({
            "id": video_id,
            "title": snippet.get("title", "Vídeo"),
            "publishedAt": snippet.get("publishedAt"),
            "thumbnail": thumbnail,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "durationSeconds": duration,
            "durationLabel": format_duration(duration),
        })
    videos.sort(key=lambda video: video.get("publishedAt") or "", reverse=True)
    return videos[:4]


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    previous = {}
    if OUTPUT.exists():
        try:
            previous = json.loads(OUTPUT.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            previous = {}

    try:
        posts = fetch_posts()
    except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as error:
        print(f"WordPress sync failed: {error}", file=sys.stderr)
        if previous.get("posts"):
            print("Keeping the last successful news snapshot.")
            posts = previous["posts"]
        else:
            raise

    videos = previous.get("videos", [])
    youtube_configured = bool(YOUTUBE_API_KEY)
    if YOUTUBE_API_KEY:
        try:
            videos = fetch_long_videos()
        except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as error:
            print(f"YouTube sync failed: {error}", file=sys.stderr)
            # Do not erase a previous working video feed because of a temporary API failure.
            videos = previous.get("videos", [])

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "posts": posts[:POST_LIMIT],
        "videos": videos[:4],
        "youtube_configured": youtube_configured,
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(payload['posts'])} posts and {len(payload['videos'])} long videos to {OUTPUT.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
