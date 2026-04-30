"""
Image Utilities
===============
Handles uploaded image validation, reading, and processing
for the inspiration/image endpoint.
"""

import logging
from typing import Tuple

from fastapi import UploadFile, HTTPException

logger = logging.getLogger(__name__)

ALLOWED_MIME_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


async def validate_and_read_image(file: UploadFile) -> Tuple[bytes, str]:
    """
    Validate an uploaded image file and return its bytes + MIME type.
    Raises HTTPException on invalid files.
    """
    # Check MIME type
    content_type = file.content_type or ""
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image format: {content_type}. "
                   f"Allowed: {', '.join(ALLOWED_MIME_TYPES.keys())}",
        )

    # Read file
    data = await file.read()

    # Check size
    if len(data) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"Image too large ({len(data) // 1024}KB). Max allowed: 10MB.",
        )

    if len(data) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    logger.info(f"Validated image: {file.filename}, {len(data)} bytes, {content_type}")
    return data, content_type
