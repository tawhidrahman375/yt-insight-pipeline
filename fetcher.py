"""Fetches video transcripts for a YouTube channel.

youtube-transcript-api only fetches a transcript for a known video ID — it has
no channel-listing capability. Listing a channel's videos here uses yt-dlp's
flat-playlist mode instead (no API key required, no video download).
"""

import os
import random
import time

import yt_dlp
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
)
from youtube_transcript_api.proxies import WebshareProxyConfig

load_dotenv()

RATE_LIMIT_WAIT_SECONDS = 5
MIN_DELAY_SECONDS = 1
MAX_DELAY_SECONDS = 3

_SKIPPABLE_ERRORS = (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable)


def _build_api() -> YouTubeTranscriptApi:
    """Builds the transcript client, routed through Webshare if credentials are set."""
    username = os.environ.get("WEBSHARE_USERNAME")
    password = os.environ.get("WEBSHARE_PASSWORD")
    if username and password:
        return YouTubeTranscriptApi(
            proxy_config=WebshareProxyConfig(proxy_username=username, proxy_password=password)
        )
    return YouTubeTranscriptApi()


_api = _build_api()


def get_channel_videos(handle: str) -> list[dict]:
    """Lists {video_id, video_title} for every video on a channel's Videos tab."""
    url = f"https://www.youtube.com/{handle}/videos"
    ydl_opts = {
        "extract_flat": True,
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    entries = info.get("entries") or []
    return [
        {"video_id": entry["id"], "video_title": entry.get("title") or ""}
        for entry in entries
        if entry.get("id")
    ]


def fetch_transcript(video_id: str) -> tuple[str | None, str | None]:
    """Fetches transcript text for one video.

    Returns (transcript_text, None) on success, or (None, reason) on failure.
    On a block/rate-limit response, waits 5s and retries once before giving up.
    """
    try:
        transcript = _api.fetch(video_id)
    except (RequestBlocked, IpBlocked):
        time.sleep(RATE_LIMIT_WAIT_SECONDS)
        try:
            transcript = _api.fetch(video_id)
        except (RequestBlocked, IpBlocked):
            return None, "blocked by YouTube (rate-limit/IP block) — retry also failed"
        except _SKIPPABLE_ERRORS as e:
            return None, f"{type(e).__name__} (after retry)"
    except _SKIPPABLE_ERRORS as e:
        return None, type(e).__name__

    return " ".join(snippet.text for snippet in transcript), None


def fetch_channel_transcripts(
    handle: str,
    channel_name: str,
    progress_callback=None,
    limit: int | None = None,
    skip_video_ids: set[str] | None = None,
) -> list[dict]:
    """Fetches transcripts for every video on a channel (or the first `limit`).

    Returns a list of {video_id, video_title, channel_name, transcript_text}.
    Videos with no transcript available are skipped (logged), not included.
    `skip_video_ids` (e.g. videos already processed in a prior run) are filtered
    out before any transcript fetch, so re-runs don't re-pay the fetch/analysis
    cost for videos already stored.
    """
    videos = get_channel_videos(handle)
    if skip_video_ids:
        videos = [v for v in videos if v["video_id"] not in skip_video_ids]
    if limit is not None:
        videos = videos[:limit]
    total = len(videos)
    results = []

    for i, video in enumerate(videos, start=1):
        if progress_callback:
            progress_callback(i, total, video)

        transcript_text, skip_reason = fetch_transcript(video["video_id"])
        if transcript_text is None:
            print(f"  [skip] {video['video_id']} ({video['video_title']!r}) — {skip_reason}")
        else:
            results.append(
                {
                    "video_id": video["video_id"],
                    "video_title": video["video_title"],
                    "channel_name": channel_name,
                    "transcript_text": transcript_text,
                }
            )

        if i < total:
            time.sleep(random.uniform(MIN_DELAY_SECONDS, MAX_DELAY_SECONDS))

    return results
