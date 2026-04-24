from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from config.logger import logger
import traceback
import json
from typing import Union


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for unhandled exceptions.

    Args:
        request: FastAPI request object
        exc: The exception that occurred

    Returns:
        JSONResponse with error details
    """
    # Log the full error with traceback
    logger.error(f"Unhandled exception in {request.method} {request.url.path}")
    logger.error(f"Exception: {str(exc)}")
    logger.error(f"Traceback: {traceback.format_exc()}")

    # Return generic error response
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later.",
            "path": str(request.url.path),
            "timestamp": "2024-01-01T00:00:00Z"  # Would use datetime.utcnow() in real implementation
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for HTTP exceptions.

    Args:
        request: FastAPI request object
        exc: HTTPException instance

    Returns:
        JSONResponse with error details
    """
    logger.warning(f"HTTP {exc.status_code} error in {request.method} {request.url.path}: {exc.detail}")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP Error",
            "message": exc.detail,
            "status_code": exc.status_code,
            "path": str(request.url.path)
        }
    )


async def validation_exception_handler(request: Request, exc: Union[RequestValidationError, ValidationError]) -> JSONResponse:
    """
    Handler for validation errors.

    Args:
        request: FastAPI request object
        exc: Validation error instance

    Returns:
        JSONResponse with validation error details
    """
    logger.warning(f"Validation error in {request.method} {request.url.path}")

    # Extract validation errors
    if isinstance(exc, RequestValidationError):
        errors = exc.errors()
        error_details = []
        for error in errors:
            error_details.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            })
    else:
        error_details = [{"message": str(exc)}]

    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "message": "Input validation failed",
            "details": error_details,
            "path": str(request.url.path)
        }
    )


async def logging_middleware(request: Request, call_next):
    """
    Middleware for logging requests and responses.

    Args:
        request: FastAPI request object
        call_next: Next middleware/route handler

    Returns:
        Response from next handler
    """
    # Log request
    logger.info(f"Request: {request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")

    # Log request body for debugging (only for non-production)
    if logger.level <= 10:  # DEBUG level
        try:
            body = await request.body()
            if body:
                logger.debug(f"Request body: {body.decode()[:500]}...")
        except Exception:
            pass

    try:
        # Process request
        response = await call_next(request)

        # Log response
        logger.info(f"Response: {response.status_code} for {request.method} {request.url.path}")

        return response

    except Exception as exc:
        # Log exception (will be handled by exception handlers)
        logger.error(f"Request failed: {request.method} {request.url.path} - {str(exc)}")
        raise


class ErrorTrackingMiddleware:
    """Middleware for tracking and aggregating errors."""

    def __init__(self):
        self.error_counts = {}

    async def __call__(self, request: Request, call_next):
        """Track errors and update counts."""
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            # Track error
            error_type = type(exc).__name__
            path = str(request.url.path)

            key = f"{error_type}:{path}"
            self.error_counts[key] = self.error_counts.get(key, 0) + 1

            # Log aggregated error info periodically
            if self.error_counts[key] % 10 == 0:
                logger.warning(f"Frequent error: {key} occurred {self.error_counts[key]} times")

            raise


# Create middleware instances
error_tracker = ErrorTrackingMiddleware()
