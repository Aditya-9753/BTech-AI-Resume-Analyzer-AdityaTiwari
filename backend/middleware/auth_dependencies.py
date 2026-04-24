"""
Authentication dependencies for FastAPI.
Provides reusable dependency functions for route protection.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from utils.security import decode_access_token
from services.auth_service import get_user_by_email
from models.user_model import UserRole
from config.logger import logger

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Extract and validate the current user from JWT token.
    Returns the user object if valid.
    """
    try:
        # Decode JWT token
        payload = decode_access_token(token)
        
        if not payload or 'sub' not in payload:
            logger.warning("Invalid token structure")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        email: str = payload.get("sub")
        user_id: str = payload.get("user_id")
        role: str = payload.get("role")
        
        if email is None:
            logger.warning("Token missing email claim")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing email",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Fetch user from database
        user = await get_user_by_email(email)
        if not user:
            logger.warning(f"User not found: {email}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_current_user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_role(*allowed_roles: str):
    """
    Create a dependency to check if user has required role.
    
    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(user = Depends(require_role("admin")):
            ...
    """
    async def check_role(current_user = Depends(get_current_user)):
        user_role = getattr(current_user, 'role', None)
        
        if not user_role:
            logger.warning(f"User has no role: {current_user.email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User role not defined",
            )
        
        # Convert to string if it's an Enum
        user_role_str = str(user_role.value) if hasattr(user_role, 'value') else str(user_role)
        
        if user_role_str not in allowed_roles:
            logger.warning(f"Access denied for user {current_user.email} - required roles: {allowed_roles}, user role: {user_role_str}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires one of the following roles: {', '.join(allowed_roles)}",
            )
        
        return current_user
    
    return check_role
