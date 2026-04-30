"""
Gemini Image Generation Service
================================
Wraps the Gemini streaming API.
Handles image extraction, saving, retry logic, and base64 encoding.
"""

import mimetypes
import os
import logging
import asyncio
import base64
import uuid
from typing import Optional
from pathlib import Path

from google import genai
from google.genai import types

from app.core.config import settings
from app.core.constants import GEMINI_MODEL, ASPECT_RATIO, IMAGE_SIZE

logger = logging.getLogger(__name__)

# Initialize client once at module load
_client: Optional[genai.Client] = None


def get_gemini_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def _build_generation_config() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level="MINIMAL",
        ),
        image_config=types.ImageConfig(
            aspect_ratio=ASPECT_RATIO,
            image_size=IMAGE_SIZE,
        ),
        response_modalities=["IMAGE", "TEXT"],
    )


def _generate_filename(ext: str) -> str:
    """Generate a unique filename for a thumbnail."""
    uid = uuid.uuid4().hex[:12]
    return f"thumbnail_{uid}{ext}"


def _save_image(data: bytes, filename: str) -> str:
    """Save image bytes to the temp directory and return full path."""
    output_dir = Path(settings.TEMP_IMAGE_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    filepath = output_dir / filename
    with open(filepath, "wb") as f:
        f.write(data)
    logger.info(f"Saved image: {filepath}")
    return str(filepath)


def _image_to_base64(data: bytes, mime_type: str) -> str:
    """Encode image bytes to data URI format."""
    b64 = base64.b64encode(data).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


async def generate_single_image(prompt: str) -> Optional[dict]:
    """
    Generate ONE thumbnail from a prompt using Gemini streaming API.
    Returns a dict with filename, url_path, and base64 on success.
    Returns None on failure.
    """
    client = get_gemini_client()

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        )
    ]

    config = _build_generation_config()

    try:
        loop = asyncio.get_event_loop()

        def _stream_generate():
            """Blocking Gemini streaming call — run in executor."""
            for chunk in client.models.generate_content_stream(
                model=GEMINI_MODEL,
                contents=contents,
                config=config,
            ):
                if chunk.parts is None:
                    continue
                for part in chunk.parts:
                    if part.inline_data and part.inline_data.data:
                        return part.inline_data
            return None

        inline_data = await loop.run_in_executor(None, _stream_generate)

        if inline_data is None:
            logger.warning("Gemini returned no image data for prompt.")
            return None

        mime_type = inline_data.mime_type or "image/jpeg"
        ext = mimetypes.guess_extension(mime_type) or ".jpg"
        # Clean up extension (mimetypes can return .jpe instead of .jpg)
        if ext in (".jpe", ".jfif"):
            ext = ".jpg"

        filename = _generate_filename(ext)
        image_data = bytes(inline_data.data)

        # Save to disk
        _save_image(image_data, filename)

        return {
            "filename": filename,
            "url_path": f"/thumbnails/{filename}",
            "base64": _image_to_base64(image_data, mime_type),
            "mime_type": mime_type,
        }

    except Exception as e:
        logger.error(f"Gemini generation error: {e}", exc_info=True)
        return None


async def generate_images(prompts: list[str], max_retries: int = 1) -> list[dict]:
    """
    Generate multiple thumbnails from a list of prompts.
    Runs sequentially (Gemini streaming requires careful handling).
    Retries once on failure per image.
    Returns list of successfully generated image dicts.
    """
    results = []

    for i, prompt in enumerate(prompts):
        logger.info(f"Generating image {i + 1}/{len(prompts)}...")
        result = await generate_single_image(prompt)

        if result is None and max_retries > 0:
            logger.info(f"Retrying image {i + 1}...")
            await asyncio.sleep(1)  # Brief pause before retry
            result = await generate_single_image(prompt)

        if result:
            result["index"] = i
            results.append(result)
        else:
            logger.warning(f"Image {i + 1} failed after retries — skipping.")

    logger.info(f"Generated {len(results)}/{len(prompts)} images successfully.")
    return results


async def generate_images_with_reference(
    prompts: list[str],
    reference_image_bytes: bytes,
    reference_mime_type: str,
    max_retries: int = 1,
) -> list[dict]:
    """
    Generate images using a reference image (for inspiration/image mode).
    Attaches the reference image to each prompt.
    """
    client = get_gemini_client()
    config = _build_generation_config()
    results = []

    for i, prompt in enumerate(prompts):
        logger.info(f"Generating image {i + 1}/{len(prompts)} with reference...")

        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_bytes(
                        data=reference_image_bytes,
                        mime_type=reference_mime_type,
                    ),
                    types.Part.from_text(text=prompt),
                ],
            )
        ]

        async def _try_generate():
            loop = asyncio.get_event_loop()

            def _stream():
                for chunk in client.models.generate_content_stream(
                    model=GEMINI_MODEL,
                    contents=contents,
                    config=config,
                ):
                    if chunk.parts is None:
                        continue
                    for part in chunk.parts:
                        if part.inline_data and part.inline_data.data:
                            return part.inline_data
                return None

            return await loop.run_in_executor(None, _stream)

        try:
            inline_data = await _try_generate()
            if inline_data is None and max_retries > 0:
                await asyncio.sleep(1)
                inline_data = await _try_generate()

            if inline_data:
                mime_type = inline_data.mime_type or "image/jpeg"
                ext = mimetypes.guess_extension(mime_type) or ".jpg"
                if ext in (".jpe", ".jfif"):
                    ext = ".jpg"
                filename = _generate_filename(ext)
                image_data = bytes(inline_data.data)
                _save_image(image_data, filename)
                results.append({
                    "index": i,
                    "filename": filename,
                    "url_path": f"/thumbnails/{filename}",
                    "base64": _image_to_base64(image_data, mime_type),
                    "mime_type": mime_type,
                })
            else:
                logger.warning(f"Image {i + 1} with reference failed.")

        except Exception as e:
            logger.error(f"Error generating image {i + 1} with reference: {e}", exc_info=True)

    return results


async def generate_images_with_references(
    prompts: list[str],
    references: list[tuple[bytes, str]],
    max_retries: int = 1,
) -> list[dict]:
    """
    Generate images using multiple attached reference images.
    Each tuple is (image_bytes, mime_type), in the order the prompt describes.
    """
    client = get_gemini_client()
    config = _build_generation_config()
    results = []

    for i, prompt in enumerate(prompts):
        logger.info(f"Generating image {i + 1}/{len(prompts)} with {len(references)} references...")

        parts = [
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
            for image_bytes, mime_type in references
        ]
        parts.append(types.Part.from_text(text=prompt))

        contents = [
            types.Content(
                role="user",
                parts=parts,
            )
        ]

        async def _try_generate():
            loop = asyncio.get_event_loop()

            def _stream():
                for chunk in client.models.generate_content_stream(
                    model=GEMINI_MODEL,
                    contents=contents,
                    config=config,
                ):
                    if chunk.parts is None:
                        continue
                    for part in chunk.parts:
                        if part.inline_data and part.inline_data.data:
                            return part.inline_data
                return None

            return await loop.run_in_executor(None, _stream)

        try:
            inline_data = await _try_generate()
            if inline_data is None and max_retries > 0:
                await asyncio.sleep(1)
                inline_data = await _try_generate()

            if inline_data:
                mime_type = inline_data.mime_type or "image/jpeg"
                ext = mimetypes.guess_extension(mime_type) or ".jpg"
                if ext in (".jpe", ".jfif"):
                    ext = ".jpg"
                filename = _generate_filename(ext)
                image_data = bytes(inline_data.data)
                _save_image(image_data, filename)
                results.append({
                    "index": i,
                    "filename": filename,
                    "url_path": f"/thumbnails/{filename}",
                    "base64": _image_to_base64(image_data, mime_type),
                    "mime_type": mime_type,
                })
            else:
                logger.warning(f"Image {i + 1} with references failed.")

        except Exception as e:
            logger.error(f"Error generating image {i + 1} with references: {e}", exc_info=True)

    return results
