# yt-insight-pipeline

## Purpose

A pipeline that pulls transcripts from YouTube videos, runs them through Claude to extract structured insights, and writes the results to Supabase.

The intended flow:
1. **Fetch** — `youtube-transcript-api` pulls the transcript for a given video ID (no API key or download required).
2. **Analyze** — the transcript is sent to Claude (`anthropic` SDK) to extract insights — e.g. key points, notable claims, topics, sentiment, or whatever the analysis prompt is tuned to pull out.
3. **Store** — results are written to Supabase (`supabase` client) for later querying, dashboarding, or downstream use by other tools.

Configuration (API keys, Supabase project URL/key) is loaded from a `.env` file via `python-dotenv`, kept out of version control. Copy `.env.example` to `.env` and fill in real values before running anything.

## Status

This is a fresh scaffold: dependencies are installed (`.venv`, `requirements.txt`) and env config is stubbed out, but no pipeline code has been written yet.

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
