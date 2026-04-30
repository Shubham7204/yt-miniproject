import logging

from fastapi import APIRouter, HTTPException, Request
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.core.constants import ThumbnailMode
from app.db.repository import save_thumbnail
from app.models.thumbnail import EditRequest, ThumbnailResponse
from app.services.gemini_service import generate_images, generate_images_with_references
from app.services.prompt_builder import build_edit_prompt
from app.utils.image_utils import validate_and_read_image
from app.utils.response_helpers import build_thumbnail_response, no_images_error_response

router = APIRouter()
logger = logging.getLogger(__name__)


async def _parse_edit_request(request: Request) -> tuple[EditRequest, list[tuple[bytes, str]], dict]:
    """
    Accept both JSON edit requests and multipart edit requests with optional images.
    Multipart image order is important:
    1. ref_file: current/reference thumbnail to preserve
    2. face_file: face identity photo to place into the thumbnail
    """
    content_type = request.headers.get("content-type", "")

    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        payload = EditRequest(
            previous_prompt=str(form.get("previous_prompt") or ""),
            edit_instruction=str(form.get("edit_instruction") or ""),
            num_images=int(str(form.get("num_images") or "4")),
        )

        references: list[tuple[bytes, str]] = []
        metadata: dict = {"input_type": "multipart"}

        ref_file = form.get("ref_file")
        if isinstance(ref_file, StarletteUploadFile):
            image_bytes, mime_type = await validate_and_read_image(ref_file)
            references.append((image_bytes, mime_type))
            metadata["reference_filename"] = ref_file.filename
            metadata["reference_mime_type"] = mime_type

        face_file = form.get("face_file")
        if isinstance(face_file, StarletteUploadFile):
            image_bytes, mime_type = await validate_and_read_image(face_file)
            references.append((image_bytes, mime_type))
            metadata["face_filename"] = face_file.filename
            metadata["face_mime_type"] = mime_type

        return payload, references, metadata

    payload = EditRequest(**(await request.json()))
    return payload, [], {"input_type": "json"}


@router.post(
    "/edit",
    response_model=ThumbnailResponse,
    summary="Edit a thumbnail using natural language instructions",
)
async def edit_thumbnail(request: Request):
    """
    Modify a previously generated thumbnail using plain English instructions.
    Also accepts multipart uploads:
    - `ref_file`: the thumbnail/style reference to preserve
    - `face_file`: the face photo to use when replacing a person
    """
    parsed_request, references, upload_metadata = await _parse_edit_request(request)
    logger.info(f"Edit request: instruction='{parsed_request.edit_instruction}', references={len(references)}")

    reference_instruction = ""
    if references:
        reference_instruction = """

=== ATTACHED IMAGE REFERENCES ===
The user attached reference images before this prompt.
- If a reference thumbnail is attached, preserve its overall layout, composition, colors, text placement, and YouTube thumbnail style unless the edit instruction says otherwise.
- If a face photo is attached, use it as the identity source for the person/face in the thumbnail. Replace the face naturally while matching lighting, angle, expression intensity, and thumbnail style.
- Do not simply paste images. Generate a polished, coherent final thumbnail.
"""

    prompts = [
        build_edit_prompt(
            previous_prompt=parsed_request.previous_prompt,
            edit_instruction=parsed_request.edit_instruction + reference_instruction,
            variation_index=i,
        )
        for i in range(parsed_request.num_images)
    ]

    if references:
        images = await generate_images_with_references(prompts=prompts, references=references)
    else:
        images = await generate_images(prompts)

    if not images:
        raise HTTPException(
            status_code=502,
            detail=no_images_error_response(ThumbnailMode.EDIT),
        )

    metadata = {
        "edit_instruction": parsed_request.edit_instruction,
        "based_on_prompt": parsed_request.previous_prompt[:200],
        **upload_metadata,
    }
    db_id = await save_thumbnail({
        "mode": ThumbnailMode.EDIT,
        "prompt": prompts[0],
        "images": [img["filename"] for img in images],
        "metadata": metadata,
    })

    return build_thumbnail_response(
        db_id=db_id,
        mode=ThumbnailMode.EDIT,
        prompt_used=prompts[0],
        images=images,
        metadata=metadata,
    )
