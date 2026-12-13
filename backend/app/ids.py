from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status


def oid_or_404(value: str) -> ObjectId:
    """URL ids are strings; Mongo ids are ObjectIds. A malformed id can't exist, so it's a 404."""
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found") from None
