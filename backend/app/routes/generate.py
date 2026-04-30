import logging

from fastapi import APIRouter, HTTPException, Request
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.core.constants import Niche, ThumbnailMode, Tone, VariationStrength
from app.db.repository import save_thumbnail
from app.models.thumbnail import GenerateRequest, ThumbnailResponse
from app.services.gemini_service import generate_images, generate_images_with_references
from app.services.prompt_builder import build_base_prompt
from app.utils.image_utils import validate_and_read_image
from app.utils.response_helpers import build_thumbnail_response, no_images_error_response

router = APIRouter()
logger = logging.getLogger(__name__)


def _as_bool(value: object, default: bool) -> bool:
    if value is None:
        return default
    return str(value).lower() in {"1", "true", "yes", "on"}


async def _parse_generate_request(request: Request) -> tuple[GenerateRequest, list[tuple[bytes, str]], dict]:
    content_type = request.headers.get("content-type", "")

    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        payload = GenerateRequest(
            idea=str(form.get("idea") or ""),
            topic=str(form.get("topic") or ""),
            niche=Niche(str(form.get("niche") or Niche.TECH.value)),
            tone=Tone(str(form.get("tone") or Tone.CLICKBAIT.value)),
            audience=str(form.get("audience") or "general"),
            include_face=_as_bool(form.get("include_face"), True),
            include_text=_as_bool(form.get("include_text"), True),
            thumbnail_text=str(form.get("thumbnail_text") or "") or None,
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

    return GenerateRequest(**(await request.json())), [], {"input_type": "json"}


@router.post("/generate", response_model=ThumbnailResponse, summary="Generate thumbnails from text description")
async def generate_thumbnail(request: Request):
    request_data, references, upload_metadata = await _parse_generate_request(request)
    logger.info(f"Generate request: idea='{request_data.idea}', niche={request_data.niche}, tone={request_data.tone}")

    face_reference_instruction = ""
    if references:
        face_reference_instruction = (
            "\n\n=== ATTACHED FACE REFERENCE ===\n"
            "A face photo is attached before this prompt. Use it as the identity source for the person in the thumbnail. "
            "Create a natural YouTube-thumbnail version of this person, matching the requested expression, lighting, and style. "
            "Do not paste the face flatly; integrate it coherently."
        )

    prompts = [
        build_base_prompt(
            idea=request_data.idea,
            topic=request_data.topic,
            niche=request_data.niche,
            tone=request_data.tone,
            audience=request_data.audience,
            include_face=True if references else request_data.include_face,
            include_text=request_data.include_text,
            thumbnail_text=request_data.thumbnail_text,
            variation_index=i,
            variation_strength=VariationStrength.MEDIUM,
        ) + face_reference_instruction
        for i in range(request_data.num_images)
    ]

    images = (
        await generate_images_with_references(prompts=prompts, references=references)
        if references
        else await generate_images(prompts)
    )

    if not images:
        raise HTTPException(status_code=502, detail=no_images_error_response(ThumbnailMode.TEXT))

    metadata = {
        "topic": request_data.topic,
        "niche": request_data.niche,
        "tone": request_data.tone,
        "audience": request_data.audience,
        "include_face": True if references else request_data.include_face,
        "include_text": request_data.include_text,
        **upload_metadata,
    }
    db_id = await save_thumbnail({
        "mode": ThumbnailMode.TEXT,
        "prompt": prompts[0],
        "images": [img["filename"] for img in images],
        "metadata": metadata,
    })

    return build_thumbnail_response(
        db_id=db_id,
        mode=ThumbnailMode.TEXT,
        prompt_used=prompts[0],
        images=images,
        metadata=metadata,
    )
