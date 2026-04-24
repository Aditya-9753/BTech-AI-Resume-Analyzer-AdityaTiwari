from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from config.logger import logger
from utils.security import decode_access_token
from services.auth_service import get_user_by_email
from models.user_model import User


security = HTTPBearer(auto_error=False)


class AuthMiddleware:
    """Authentication middleware for protecting routes."""

    def __init__(self, required: bool = True):
        self.required = required

    async def __call__(self, request: Request) -> Optional[User]:
        """Authenticate user from JWT token."""
        try:
            # Extract token from Authorization header
            credentials: Optional[HTTPAuthorizationCredentials] = await security(request)

            if not credentials:
                if self.required:
                    raise HTTPException(
                        status_code=401,
                        detail="Authorization header missing"
                    )
                return None

            # Decode and validate token
            payload = decode_access_token(credentials.credentials)
            if not payload or 'sub' not in payload:
                if self.required:
                    raise HTTPException(
                        status_code=401,
                        detail="Invalid or expired token"
                    )
                return None

            # Get user from database
            user = await get_user_by_email(payload['sub'])
            if not user:
                if self.required:
                    raise HTTPException(
                        status_code=401,
                        detail="User not found"
                    )
                return None

            # Attach user to request state
            request.state.user = user
            return user

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            if self.required:
                raise HTTPException(
                    status_code=401,
                    detail="Authentication failed"
                )
            return None


# Dependency functions for routes
async def get_current_user(request: Request) -> User:
    """Get current authenticated user (required)."""
    auth = AuthMiddleware(required=True)
    return await auth(request)


async def get_current_user_optional(request: Request) -> Optional[User]:
    """Get current user if authenticated (optional)."""
    auth = AuthMiddleware(required=False)
    return await auth(request)


async def require_admin(user: User = Depends(get_current_user)) -> User:
    """Require admin privileges."""
    if not user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admin privileges required"
        )
    return user


# Role-based access control helpers
def has_role(user: User, role: str) -> bool:
    """Check if user has specific role."""
    if role == "admin":
        return user.is_admin
    elif role == "user":
        return True  # All authenticated users are users
    return False


def require_role(role: str):
    """Create dependency for role-based access."""
    async def role_checker(user: User = Depends(get_current_user)) -> User:
        if not has_role(user, role):
            raise HTTPException(
                status_code=403,
                detail=f"{role.title()} role required"
            )
        return user
    return role_checker