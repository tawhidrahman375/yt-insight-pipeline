-- yt-insight-pipeline schema
-- Not run yet — apply manually against the target Supabase project when ready.

create extension if not exists vector;

-- video_id is unique as a DB-level backstop; the app already skips videos it
-- has already stored, this just guards against a race/rerun inserting a dupe.
create table if not exists youtube_insights (
    id uuid primary key default gen_random_uuid(),
    channel_name text not null,
    video_id text not null unique,
    video_title text,
    transcript_length integer,
    key_insights jsonb,
    hooks jsonb,
    tactics jsonb,
    quotes jsonb,
    raw_summary text,
    processed_at timestamptz not null default now()
);

create table if not exists insights_embeddings (
    id uuid primary key default gen_random_uuid(),
    insight_id uuid not null references youtube_insights(id) on delete cascade,
    embedding vector(1536),
    content_chunk text,
    created_at timestamptz not null default now()
);
