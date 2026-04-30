import logging
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Request
from starlette.datastructures import UploadFile as StarletteUploadFile
from typing import Optional

from app.models.thumbnail import YoutubeInspirationRequest, ThumbnailResponse
from app.services.prompt_builder import build_youtube_inspiration_prompt, build_image_inspiration_prompt
from app.services.gemini_service import generate_images, generate_images_with_references
from app.services.youtube_service import analyze_youtube_url
from app.db.repository import save_thumbnail
from app.utils.image_utils import validate_and_read_image
from app.utils.response_helpers import build_thumbnail_response, no_images_error_response
from app.core.constants import ThumbnailMode, Niche, Tone

router = APIRouter()
logger = logging.getLogger(__name__)


async def _parse_youtube_request(request: Request) -> tuple[YoutubeInspirationRequest, list[tuple[bytes, str]], dict]:
    content_type = request.headers.get("content-type", "")

    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        payload = YoutubeInspirationRequest(
            youtube_url=str(form.get("youtube_url") or ""),
            idea=str(form.get("idea") or ""),
            niche=Niche(str(form.get("niche"))) if form.get("niche") else None,
            tone=Tone(str(form.get("tone") or Tone.CLICKBAIT.value)),
            num_images=int(str(form.get("num_images") or "4")),
        )

        references: list[tuple[bytes, str]] = []
        metadata: dict = {"input_type": "multipart"}
        face_file = form.get("face_file")
        if isinstance(face_file, StarletteUploadFile):
            image_bytes, mime_type = await validate_and_read_image(face_file)
            references.append((image_bytes, mime_type))
            metadata["face_filename"] = face_file.filename
            metadata["face_mime_type"] = mime_type

        return payload, references, metadata

    return YoutubeInspirationRequest(**(await request.json())), [], {"input_type": "json"}


@router.post(
    "/inspiration/youtube",
    response_model=ThumbnailResponse,
    summary="Generate thumbnails inspired by a YouTube creator's style",
)
async def inspiration_youtube(request: Request):
    """
    Analyze a YouTube video/channel URL and generate thumbnails
    that are stylistically inspired by that creator.

    - `youtube_url`: Any YouTube video or channel URL
    - `idea`: Your thumbnail concept
    - `niche`: Override detected niche (optional)
    - `tone`: Desired tone (optional, defaults to clickbait)
    - `num_images`: Number of variations (1–4)
    """
    request_data, references, upload_metadata = await _parse_youtube_request(request)
    logger.info(f"YouTube inspiration: url={request_data.youtube_url}, idea='{request_data.idea}'")

    # Analyze the YouTube URL for style context
    try:
        yt_analysis = await analyze_youtube_url(request_data.youtube_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"YouTube analysis failed: {e}")
        raise HTTPException(status_code=502, detail=f"Could not analyze YouTube URL: {str(e)}")

    style_description = yt_analysis["style_description"]
    face_reference_instruction = ""
    if references:
        face_reference_instruction = (
            "\n\n=== ATTACHED FACE REFERENCE ===\n"
            "A face photo is attached before this prompt. Use it as the identity source for the person in the thumbnail, "
            "while still following the YouTube creator-inspired style. Integrate the face naturally."
        )

    # Build prompts for each variation
    prompts = [
        build_youtube_inspiration_prompt(
            idea=request_data.idea,
            channel_style_description=style_description,
            niche=request_data.niche,
            tone=request_data.tone,
            variation_index=i,
        ) + face_reference_instruction
        for i in range(request_data.num_images)
    ]

    images = (
        await generate_images_with_references(prompts=prompts, references=references)
        if references
        else await generate_images(prompts)
    )

    if not images:
        raise HTTPException(
            status_code=502,
            detail=no_images_error_response(ThumbnailMode.INSPIRATION_YOUTUBE),
        )

    metadata = {
        "youtube_url": request_data.youtube_url,
        "channel": yt_analysis["channel_info"].get("channel_name"),
        "niche": request_data.niche,
        "tone": request_data.tone,
        "style_description": style_description[:300],
        **upload_metadata,
    }
    db_id = await save_thumbnail({
        "mode": ThumbnailMode.INSPIRATION_YOUTUBE,
        "prompt": prompts[0],
        "images": [img["filename"] for img in images],
        "metadata": metadata,
    })

    return build_thumbnail_response(
        db_id=db_id,
        mode=ThumbnailMode.INSPIRATION_YOUTUBE,
        prompt_used=prompts[0],
        images=images,
        metadata=metadata,
    )


@router.post(
    "/inspiration/image",
    response_model=ThumbnailResponse,
    summary="Generate thumbnails inspired by an uploaded reference image",
)
async def inspiration_image(
    idea: str = Form(..., description="Your thumbnail concept"),
    num_images: int = Form(default=4, ge=1, le=4),
    file: UploadFile = File(..., description="Reference thumbnail image (JPG/PNG/WEBP, max 10MB)"),
    face_file: Optional[UploadFile] = File(default=None, description="Optional face photo to use as identity reference"),
):
    """
    Upload any thumbnail image as a style reference.
    The AI will analyze its composition, color scheme, and layout
    and generate new original thumbnails inspired by it.

    - `idea`: Your thumbnail concept
    - `num_images`: Number of variations (1–4)
    - `file`: Reference image to inspire from
    """
    logger.info(f"Image inspiration: idea='{idea}', file={file.filename}")

    # Validate and read uploaded image
    image_bytes, mime_type = await validate_and_read_image(file)
    references = [(image_bytes, mime_type)]
    face_mime_type = None
    if face_file:
        face_bytes, face_mime_type = await validate_and_read_image(face_file)
        references.append((face_bytes, face_mime_type))

    # Build prompts
    prompts = [
        build_image_inspiration_prompt(idea=idea, variation_index=i) + (
            "\n\n=== ATTACHED FACE REFERENCE ===\n"
            "A face photo is also attached. Use it as the identity source for the person in the new thumbnail. "
            "Keep the reference thumbnail's style/layout energy while integrating this face naturally."
            if face_file else ""
        )
        for i in range(num_images)
    ]

    # Generate with reference image attached
    images = await generate_images_with_references(prompts=prompts, references=references)

    if not images:
        raise HTTPException(
            status_code=502,
            detail=no_images_error_response(ThumbnailMode.INSPIRATION_IMAGE),
        )

    metadata = {
        "reference_filename": file.filename,
        "reference_mime_type": mime_type,
        "face_filename": face_file.filename if face_file else None,
        "face_mime_type": face_mime_type,
        "idea": idea,
    }
    db_id = await save_thumbnail({
        "mode": ThumbnailMode.INSPIRATION_IMAGE,
        "prompt": prompts[0],
        "images": [img["filename"] for img in images],
        "metadata": metadata,
    })

    return build_thumbnail_response(
        db_id=db_id,
        mode=ThumbnailMode.INSPIRATION_IMAGE,
        prompt_used=prompts[0],
        images=images,
        metadata=metadata,
    )
