import logging
from fastapi import APIRouter, HTTPException

from app.models.thumbnail import RegenerateRequest, ThumbnailResponse
from app.services.prompt_builder import build_regenerate_prompt
from app.services.gemini_service import generate_images
from app.db.repository import save_thumbnail
from app.utils.response_helpers import build_thumbnail_response, no_images_error_response
from app.core.constants import ThumbnailMode

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    "/regenerate",
    response_model=ThumbnailResponse,
    summary="Regenerate variations of a previous thumbnail",
)
async def regenerate_thumbnail(request: RegenerateRequest):
    """
    Generate fresh variations of a previously generated thumbnail.

    - `previous_prompt`: The prompt returned from a previous generation
    - `variation_strength`: How different the new versions should be
      - `subtle`: Minor tweaks, same composition
      - `medium`: Different colors/layout, same concept
      - `strong`: Full reimagination, same idea only
    - `num_images`: Number of new variations (1–4)
    """
    logger.info(f"Regenerate: strength={request.variation_strength}, num={request.num_images}")

    prompts = [
        build_regenerate_prompt(
            previous_prompt=request.previous_prompt,
            variation_strength=request.variation_strength,
            variation_index=i,
        )
        for i in range(request.num_images)
    ]

    images = await generate_images(prompts)

    if not images:
        raise HTTPException(
            status_code=502,
            detail=no_images_error_response(ThumbnailMode.REGENERATE),
        )

    metadata = {
        "variation_strength": request.variation_strength,
        "based_on_prompt": request.previous_prompt[:200],
    }
    db_id = await save_thumbnail({
        "mode": ThumbnailMode.REGENERATE,
        "prompt": prompts[0],
        "images": [img["filename"] for img in images],
        "metadata": metadata,
    })

    return build_thumbnail_response(
        db_id=db_id,
        mode=ThumbnailMode.REGENERATE,
        prompt_used=prompts[0],
        images=images,
        metadata=metadata,
    )
