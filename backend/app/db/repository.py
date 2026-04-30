import logging
from datetime import datetime
from typing import Optional
from bson import ObjectId

from app.db.mongo import get_collection

logger = logging.getLogger(__name__)

COLLECTION = "thumbnails"


def _serialize(doc: dict) -> dict:
    """Convert ObjectId to string for JSON serialization."""
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc


async def save_thumbnail(data: dict) -> str:
    """Insert a new thumbnail record and return its ID."""
    collection = get_collection(COLLECTION)
    data["created_at"] = datetime.utcnow()
    result = await collection.insert_one(data)
    logger.info(f"Saved thumbnail with id: {result.inserted_id}")
    return str(result.inserted_id)


async def get_thumbnail_by_id(thumbnail_id: str) -> Optional[dict]:
    """Fetch a single thumbnail by ID."""
    collection = get_collection(COLLECTION)
    try:
        doc = await collection.find_one({"_id": ObjectId(thumbnail_id)})
        return _serialize(doc) if doc else None
    except Exception:
        return None


async def get_recent_thumbnails(limit: int = 20, skip: int = 0) -> list[dict]:
    """Fetch recent thumbnails ordered by creation date."""
    collection = get_collection(COLLECTION)
    cursor = collection.find({}).sort("created_at", -1).skip(skip).limit(limit)
    docs = await cursor.to_list(length=limit)
    return [_serialize(doc) for doc in docs]


async def delete_thumbnail(thumbnail_id: str) -> bool:
    """Delete a thumbnail record."""
    collection = get_collection(COLLECTION)
    try:
        result = await collection.delete_one({"_id": ObjectId(thumbnail_id)})
        return result.deleted_count > 0
    except Exception:
        return False
