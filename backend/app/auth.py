"""
Authentication utilities for verifying Supabase JWT tokens
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import httpx
from functools import lru_cache
from app.config import get_settings

security = HTTPBearer()


@lru_cache()
def get_jwks():
    """Fetch JWKS (JSON Web Key Set) from Supabase"""
    settings = get_settings()
    # Extract project ref from URL (e.g., https://kdsotejbzsztbfnwrhei.supabase.co)
    project_ref = settings.supabase_url.split("//")[1].split(".")[0]
    jwks_url = f"https://{project_ref}.supabase.co/auth/v1/jwks"

    try:
        response = httpx.get(jwks_url, timeout=10.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch JWKS: {str(e)}"
        )


def verify_token(token: str) -> dict:
    """
    Verify and decode a Supabase JWT token

    Args:
        token: JWT token string

    Returns:
        dict: Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    settings = get_settings()

    try:
        # For development/testing, you can verify using the JWT secret
        # In production, use JWKS for better security

        # Get the JWT secret from Supabase (this is the service_role key or JWT secret)
        # For the anon key verification, we'll use the project's JWT secret

        # Decode without verification first to get the header
        unverified_header = jwt.get_unverified_header(token)

        # Verify the token
        # Note: Supabase uses HS256 algorithm with the JWT secret
        payload = jwt.decode(
            token,
            settings.supabase_key,  # This should be your JWT secret, not anon key
            algorithms=["HS256"],
            options={"verify_aud": False}  # Supabase doesn't always set audience
        )

        return payload

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    FastAPI dependency to get the current authenticated user

    Usage:
        @app.get("/protected")
        async def protected_route(user: dict = Depends(get_current_user)):
            return {"user_id": user["sub"], "email": user.get("email")}
    """
    token = credentials.credentials
    user = verify_token(token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[dict]:
    """
    FastAPI dependency to optionally get the current user
    Returns None if no token is provided
    """
    if not credentials:
        return None

    try:
        return verify_token(credentials.credentials)
    except HTTPException:
        return None
