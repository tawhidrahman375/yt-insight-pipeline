"""Runs the full pipeline across configured channels: fetch -> analyze -> store."""

import argparse

from config import CHANNELS
from fetcher import fetch_channel_transcripts
from processor import get_existing_video_ids, get_supabase_client, process_transcript


def short_label(channel_name: str) -> str:
    return channel_name.split()[-1]


def run_channel(channel: dict, supabase, limit: int | None = None) -> int:
    label = short_label(channel["name"])

    def progress(i, total, video):
        print(f"[{label}] Fetching video {i}/{total}...")

    print(f"\n=== {channel['name']} ({channel['handle']}) ===")
    existing_ids = get_existing_video_ids(supabase, channel["name"])
    transcripts = fetch_channel_transcripts(
        channel["handle"], channel["name"], progress_callback=progress, limit=limit, skip_video_ids=existing_ids
    )
    print(f"[{label}] {len(existing_ids)} already processed (skipped), {len(transcripts)} new transcript(s) pulled, extracting insights...")

    saved = 0
    for i, transcript in enumerate(transcripts, start=1):
        print(f"[{label}] Processing {i}/{len(transcripts)}: {transcript['video_title']!r}...")
        try:
            row = process_transcript(supabase, transcript)
        except Exception as e:
            print(f"[{label}]   FAILED ({transcript['video_id']}): {e}")
            continue
        print(f"[{label}]   saved -> youtube_insights id={row['id']}")
        saved += 1

    return saved


def main():
    parser = argparse.ArgumentParser(description="Fetch, analyze, and store YouTube channel insights.")
    parser.add_argument("--handle", help="Only run one channel by handle, e.g. @RobWalling")
    parser.add_argument("--limit", type=int, help="Only fetch the first N videos per channel (for testing)")
    args = parser.parse_args()

    channels = CHANNELS
    if args.handle:
        channels = [c for c in CHANNELS if c["handle"].lower() == args.handle.lower()]
        if not channels:
            raise SystemExit(f"No channel configured with handle {args.handle}")

    supabase = get_supabase_client()

    total_saved = 0
    for channel in channels:
        total_saved += run_channel(channel, supabase, limit=args.limit)

    print(f"\nTotal: {total_saved} row(s) written to youtube_insights across {len(channels)} channel(s)")


if __name__ == "__main__":
    main()
