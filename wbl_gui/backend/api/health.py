"""
Health check endpoint for WBL Studio backend.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
def health_check():
    """
    Health check endpoint.

    Returns:
        JSON object with status and message
    """
    return {
        "status": "ok",
        "message": "WBL Studio backend is running",
    }

