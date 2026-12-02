# yt-insight-pipeline

YouTube transcript → Claude analysis → Supabase storage pipeline.

Built to run competitor research at scale. Fetches transcripts via
`youtube-transcript-api` (no YouTube API key, no yt-dlp), sends them
to Claude for structured insight extraction, writes results to Supabase.
Transcript fetches routed through Webshare residential proxies to avoid
rate limits at volume.

Used to analyse 104 competitor videos frame-by-frame for
[Countrees](https://countrees.org) — extracting format patterns,
hook structures, and view-count signals across a geography content niche.

## Stack

- `youtube-transcript-api` — keyless transcript fetching
- `anthropic` — Claude-powered analysis
- `supabase` — Postgres storage
- `python-dotenv` — env config

## Setup

```bash
python -m venv .venv
pip install -r requirements.txt
cp .env.example .env  # fill in ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_KEY
python main.py
```

`SUPABASE_KEY` must be the service role key, not the anon key.
