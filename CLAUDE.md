# yt-insight-pipeline

## Purpose

A pipeline that pulls transcripts from YouTube videos, runs them through Claude to extract structured insights, and writes the results to Supabase.

The intended flow:
1. **Fetch** — `youtube-transcript-api` pulls the transcript for a given video ID (no API key or download required).
2. **Analyze** — the transcript is sent to Claude (`anthropic` SDK) to extract insights — e.g. key points, notable claims, topics, sentiment, or whatever the analysis prompt is tuned to pull out.
3. **Store** — results are written to Supabase (`supabase` client) for later querying, dashboarding, or downstream use by other tools.

Configuration (API keys, Supabase project URL/key) is loaded from a `.env` file via `python-dotenv`, kept out of version control. Copy `.env.example` to `.env` and fill in real values before running anything.

## Status

Pipeline code is written: `fetcher.py` (list + transcript fetch), `processor.py`
(Claude extraction + Supabase write), `main.py` (orchestrates across
`config.CHANNELS`). Each run skips videos already stored for a channel
(`processor.get_existing_video_ids`), so re-running only pays for new videos —
important since this runs unattended on a schedule (see "Running as a
service" below).

`db_setup.sql` has not been applied yet — run it against the target Supabase
project (`video_id` is `unique`, both as app-level dedup and a DB backstop)
before the first real run.

## Stack

- `youtube-transcript-api` — transcript fetching
- `anthropic` — Claude analysis
- `supabase` — Postgres storage via Supabase
- `python-dotenv` — env var loading

## Setup

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt   # Windows
# .venv/bin/pip install -r requirements.txt     # macOS/Linux
cp .env.example .env   # then fill in ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_KEY
```

## Running as a service

No persistent server process — a `systemd` timer runs `main.py` once a day
and exits. That's the cheapest way to keep this current: no idle process
sitting on the VPS between runs, and Supabase (not a custom API) is the
query layer for the stored insights. `scripts/run_pipeline.sh` wraps the run
with a lock file (skips instead of overlapping if a previous run is still
going) and appends to `logs/pipeline.log`.

Install on the VPS (adjust the path in the unit files first if the repo
isn't at `/root/yt-insight-pipeline`):

```bash
sudo cp deploy/yt-insight-pipeline.service deploy/yt-insight-pipeline.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now yt-insight-pipeline.timer
```

Check it:

```bash
systemctl list-timers yt-insight-pipeline.timer   # next scheduled run
tail -f logs/pipeline.log                         # last/ongoing run output
sudo systemctl start yt-insight-pipeline.service   # trigger a run immediately
```

Change the schedule by editing `OnCalendar` in the `.timer` unit, then
`daemon-reload` + restart the timer.
