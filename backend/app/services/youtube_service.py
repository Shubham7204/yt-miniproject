"""
YouTube Inspiration Service
============================
Extracts channel/video style metadata from YouTube URLs.
Uses yt-dlp for metadata extraction (no API key required).
Falls back to URL parsing if yt-dlp is unavailable.
"""

import logging
import re
import asyncio
from typing import Optional
from urllib.parse import urlparse, parse_qs

logger = logging.getLogger(__name__)


def _extract_video_id(url: str) -> Optional[str]:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r"(?:v=|youtu\.be/|/embed/|/v/|/e/)([a-zA-Z0-9_-]{11})",
        r"^([a-zA-Z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def _extract_channel_info(url: str) -> dict:
    """
    Extract basic channel info from URL structure.
    Returns what we can parse without making API calls.
    """
    parsed = urlparse(url)
    path = parsed.path

    channel_name = "Unknown Creator"
    channel_type = "general"

    if "/@" in path:
        channel_name = path.split("/@")[1].split("/")[0]
    elif "/channel/" in path:
        channel_name = path.split("/channel/")[1].split("/")[0][:20]
    elif "/c/" in path:
        channel_name = path.split("/c/")[1].split("/")[0]
    elif "/user/" in path:
        channel_name = path.split("/user/")[1].split("/")[0]

    return {
        "channel_name": channel_name,
        "video_id": _extract_video_id(url),
        "url": url,
    }


async def _fetch_metadata_with_ytdlp(url: str) -> Optional[dict]:
    """
    Attempt to fetch video/channel metadata using yt-dlp.
    Returns None if yt-dlp is unavailable or fetch fails.
    """
    try:
        import yt_dlp

        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": True,
            "skip_download": True,
        }

        loop = asyncio.get_event_loop()

        def _extract():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                return ydl.extract_info(url, download=False)

        info = await loop.run_in_executor(None, _extract)

        if not info:
            return None

        return {
            "title": info.get("title", ""),
            "channel": info.get("channel", info.get("uploader", "")),
            "description": (info.get("description", "") or "")[:500],
            "tags": info.get("tags", [])[:10],
            "categories": info.get("categories", []),
            "view_count": info.get("view_count", 0),
            "like_count": info.get("like_count", 0),
            "thumbnail_url": info.get("thumbnail", ""),
        }

    except ImportError:
        logger.info("yt-dlp not installed — falling back to URL parsing only.")
        return None
    except Exception as e:
        logger.warning(f"yt-dlp extraction failed: {e}")
        return None


def _build_style_description(metadata: Optional[dict], channel_info: dict) -> str:
    """
    Build a natural language style description from available metadata.
    This is what gets injected into the prompt builder.
    """
    if not metadata:
        # Fallback: use channel name to infer style
        channel_name = channel_info.get("channel_name", "this creator")
        return f"""Creator: {channel_name}
Style inference (based on URL only — no metadata available):
- Bold, high-contrast thumbnails typical of successful YouTube channels
- Strong emotional expressions, exaggerated reactions
- Clear readable text with dark outlines
- Saturated color palette with high visual energy
- Subject (person or object) prominently placed on left or right third
- Fast-attention-grabbing composition designed for scroll-stopping effect"""

    channel = metadata.get("channel") or channel_info.get("channel_name", "Unknown")
    title = metadata.get("title", "")
    tags = metadata.get("tags", [])
    categories = metadata.get("categories", [])

    # Infer niche from tags/categories/title
    niche_keywords = {
        "tech": ["tech", "technology", "software", "code", "programming", "ai", "machine learning"],
        "finance": ["money", "invest", "finance", "crypto", "stock", "wealth", "trading"],
        "gaming": ["game", "gaming", "minecraft", "fortnite", "gameplay", "fps", "rpg"],
        "fitness": ["fitness", "gym", "workout", "weight", "muscle", "health", "diet"],
        "travel": ["travel", "vlog", "adventure", "explore", "trip", "world"],
        "cooking": ["cook", "recipe", "food", "baking", "chef", "meal"],
    }

    detected_niche = "general content"
    all_keywords = " ".join([title] + tags + categories).lower()
    for niche, keywords in niche_keywords.items():
        if any(kw in all_keywords for kw in keywords):
            detected_niche = niche
            break

    return f"""Creator: {channel}
Video Title Reference: {title[:100] if title else 'N/A'}
Detected Content Niche: {detected_niche}
Tags/Keywords: {', '.join(tags[:5]) if tags else 'N/A'}

Inferred Thumbnail Style:
- Niche-appropriate visual language for {detected_niche} content
- High-energy, click-worthy composition typical of successful {detected_niche} channels
- Bold text overlay with high contrast — readable at small thumbnail sizes
- Strong emotional or dramatic visual element as the focal point
- Color palette and lighting consistent with top {detected_niche} creators
- Professional YouTube design quality — optimized for CTR"""


async def analyze_youtube_url(url: str) -> dict:
    """
    Main entry point for YouTube inspiration analysis.
    Returns a dict with style_description (for prompt builder) and raw metadata.
    """
    # Validate it looks like a YouTube URL
    if not any(domain in url for domain in ["youtube.com", "youtu.be"]):
        raise ValueError("Invalid YouTube URL — must be a youtube.com or youtu.be link.")

    channel_info = _extract_channel_info(url)
    metadata = await _fetch_metadata_with_ytdlp(url)
    style_description = _build_style_description(metadata, channel_info)

    return {
        "channel_info": channel_info,
        "metadata": metadata,
        "style_description": style_description,
    }
