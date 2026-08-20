# yt-insight-pipeline

See [CLAUDE.md](CLAUDE.md) for what this project does.

## Setup

1. Clone repo
2. `python -m venv .venv`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in credentials (`SUPABASE_KEY` must be the service role key, not the anon key)
5. Apply `db_setup.sql` against the Supabase project (not run automatically)
6. Run once manually: `python main.py`
7. To run on a schedule instead of by hand, see "Running as a service" in [CLAUDE.md](CLAUDE.md)
