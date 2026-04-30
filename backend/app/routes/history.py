import logging
from fastapi import APIRouter, HTTPException, Query

from app.db.repository import get_recent_thumbnails, get_thumbnail_by_id, delete_thumbnail
from app.models.thumbnail import HistoryResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get(
    "/history",
    response_model=HistoryResponse,
    summary="Get recent thumbnail generation history",
)
async def get_history(
    limit: int = Query(default=20, ge=1, le=100, description="Number of records to return"),
    skip: int = Query(default=0, ge=0, description="Number of records to skip (for pagination)"),
):
    """
    Retrieve a paginated list of past thumbnail generations.
    Ordered by most recent first.
    """
    items = await get_recent_thumbnails(limit=limit, skip=skip)
    return HistoryResponse(total=len(items), items=items)


@router.get(
    "/history/{thumbnail_id}",
    summary="Get a specific thumbnail record by ID",
)
async def get_thumbnail(thumbnail_id: str):
    """Retrieve a single thumbnail record by its MongoDB ID."""
    doc = await get_thumbnail_by_id(thumbnail_id)
    if not doc:
        raise HTTPException(status_code=404, detail=f"Thumbnail '{thumbnail_id}' not found.")
    return doc


@router.delete(
    "/history/{thumbnail_id}",
    summary="Delete a thumbnail record",
)
async def delete_thumbnail_record(thumbnail_id: str):
    """Delete a thumbnail record from the database."""
    deleted = await delete_thumbnail(thumbnail_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Thumbnail '{thumbnail_id}' not found.")
    return {"deleted": True, "id": thumbnail_id}
