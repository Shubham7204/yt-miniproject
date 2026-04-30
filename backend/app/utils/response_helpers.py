"""
Response Helpers
================
Shared utilities for building consistent API responses.
"""

from typing import List
from app.models.thumbnail import ThumbnailImage, ThumbnailResponse


def build_thumbnail_response(
    db_id: str,
    mode: str,
    prompt_used: str,
    images: List[dict],
    metadata: dict,
) -> ThumbnailResponse:
    """
    Build a standardized ThumbnailResponse from raw generation results.
    """
    image_list = [
        ThumbnailImage(
            index=img["index"],
            url=img["url_path"],
            filename=img["filename"],
        )
        for img in images
    ]

    return ThumbnailResponse(
        id=db_id,
        mode=mode,
        prompt_used=prompt_used,
        images=image_list,
        num_generated=len(image_list),
        metadata=metadata,
    )


def no_images_error_response(mode: str) -> dict:
    """Return a structured error when Gemini fails to produce any images."""
    return {
        "error": "generation_failed",
        "mode": mode,
        "message": "Gemini failed to generate images for this request. "
                   "Try rephrasing your idea or changing the niche/tone.",
        "suggestions": [
            "Be more specific about the visual content",
            "Try a different niche or tone",
            "Simplify your idea description",
        ],
    }
