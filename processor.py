"""Extracts structured insights from a transcript with Claude and writes them to Supabase."""

import os
from typing import List

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from supabase import Client, create_client

load_dotenv()

MODEL = "claude-sonnet-4-6"

_anthropic = Anthropic()

EXTRACTION_PROMPT = """\
You're analyzing a transcript from a business/marketing YouTube video to build a \
searchable knowledge base of insights, hooks, tactics, and quotes.

Video title: {video_title}
Channel: {channel_name}

Transcript:
{transcript_text}

Extract:
- key_insights: the most valuable, non-obvious insights from this video (max 10, ranked by value)
- hooks: opening lines or attention-grabbing tactics the speaker uses
- tactics: specific, actionable tactics mentioned (things someone could actually go do)
- quotes: the best verbatim quotes worth keeping, exactly as spoken
- raw_summary: a 2-3 paragraph overview of what the video covers

If a category has nothing worth extracting, return an empty list rather than padding it.\
"""


class VideoInsights(BaseModel):
    key_insights: List[str] = Field(max_length=10)
    hooks: List[str]
    tactics: List[str]
    quotes: List[str]
    raw_summary: str


def get_supabase_client() -> Client:
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])


def get_existing_video_ids(supabase: Client, channel_name: str) -> set[str]:
    """Returns video_ids already stored for a channel, so callers can skip re-processing them."""
    result = supabase.table("youtube_insights").select("video_id").eq("channel_name", channel_name).execute()
    return {row["video_id"] for row in result.data}


def extract_insights(transcript: dict) -> VideoInsights:
    """Sends a transcript dict to Claude and returns structured insights.

    transcript: {video_id, video_title, channel_name, transcript_text}
    """
    prompt = EXTRACTION_PROMPT.format(
        video_title=transcript["video_title"],
        channel_name=transcript["channel_name"],
        transcript_text=transcript["transcript_text"],
    )

    response = _anthropic.messages.parse(
        model=MODEL,
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
        output_format=VideoInsights,
    )
    return response.parsed_output


def save_insights(supabase: Client, transcript: dict, insights: VideoInsights) -> dict:
    """Writes one row to youtube_insights. Returns the inserted row."""
    row = {
        "channel_name": transcript["channel_name"],
        "video_id": transcript["video_id"],
        "video_title": transcript["video_title"],
        "transcript_length": len(transcript["transcript_text"]),
        "key_insights": insights.key_insights,
        "hooks": insights.hooks,
        "tactics": insights.tactics,
        "quotes": insights.quotes,
        "raw_summary": insights.raw_summary,
    }
    result = supabase.table("youtube_insights").insert(row).execute()
    return result.data[0]


def process_transcript(supabase: Client, transcript: dict) -> dict:
    """Extracts insights for one transcript and writes the row to Supabase."""
    insights = extract_insights(transcript)
    return save_insights(supabase, transcript, insights)
