"""
Authentication routes for testing and user management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.auth import get_current_user, get_current_user_optional
from typing import Optional

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    """
    Get current authenticated user information
    Requires valid JWT token in Authorization header

    Example:
        curl -H "Authorization: Bearer <token>" http://localhost:8000/auth/me
    """
    return {
        "user_id": user.get("sub"),
        "email": user.get("email"),
        "role": user.get("role"),
        "user_metadata": user.get("user_metadata", {}),
        "app_metadata": user.get("app_metadata", {}),
    }


@router.get("/status")
async def auth_status(user: Optional[dict] = Depends(get_current_user_optional)):
    """
    Check authentication status
    Returns user info if authenticated, or guest status if not
    """
    if user:
        return {
            "authenticated": True,
            "user_id": user.get("sub"),
            "email": user.get("email"),
        }
    else:
        return {
            "authenticated": False,
            "message": "Not authenticated"
        }


@router.get("/protected")
async def protected_route(user: dict = Depends(get_current_user)):
    """
    Example protected route that requires authentication
    """
    return {
        "message": f"Hello {user.get('email')}! This is a protected route.",
        "user_id": user.get("sub"),
        "timestamp": user.get("iat"),
    }
