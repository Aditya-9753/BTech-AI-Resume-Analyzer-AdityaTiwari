from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
from collections import defaultdict, deque
from typing import Optional, Dict, Any
from config.logger import logger
from config.settings import settings


class RateLimiter:
    """
    Advanced rate limiter with multiple strategies and burst handling.
    """

    def __init__(
        self,
        requests_per_minute: int = None,
        requests_per_hour: int = None,
        burst_limit: int = None,
        window_seconds: int = 60
    ):
        """
        Initialize rate limiter.

        Args:
            requests_per_minute: Max requests per minute
            requests_per_hour: Max requests per hour
            burst_limit: Max burst requests
            window_seconds: Time window in seconds
        """
        self.requests_per_minute = requests_per_minute or settings.RATE_LIMIT_REQUESTS_PER_MINUTE
        self.requests_per_hour = requests_per_hour or (self.requests_per_minute * 60)
        self.burst_limit = burst_limit or (self.requests_per_minute * 2)
        self.window_seconds = window_seconds

        # Storage for request tracking
        self.requests_minute: Dict[str, deque] = defaultdict(deque)
        self.requests_hour: Dict[str, deque] = defaultdict(deque)
        self.burst_counts: Dict[str, int] = defaultdict(int)
        self.last_reset: Dict[str, datetime] = {}

    def _clean_old_requests(self, client_key: str, current_time: datetime) -> None:
        """Clean old requests from tracking structures."""
        # Clean minute window
        cutoff_minute = current_time - timedelta(seconds=60)
        while self.requests_minute[client_key] and self.requests_minute[client_key][0] < cutoff_minute:
            self.requests_minute[client_key].popleft()

        # Clean hour window
        cutoff_hour = current_time - timedelta(seconds=3600)
        while self.requests_hour[client_key] and self.requests_hour[client_key][0] < cutoff_hour:
            self.requests_hour[client_key].popleft()

        # Reset burst count periodically
        if client_key in self.last_reset:
            if (current_time - self.last_reset[client_key]).seconds >= 60:
                self.burst_counts[client_key] = 0
                self.last_reset[client_key] = current_time
        else:
            self.last_reset[client_key] = current_time

    def _get_client_key(self, request: Request) -> str:
        """Generate client key from request."""
        # Use IP address as primary key
        client_ip = request.client.host if request.client else "unknown"

        # Could extend with user ID if authenticated
        user_id = getattr(request.state, 'user', None)
        if user_id:
            return f"{user_id.id}:{client_ip}"

        return client_ip

    def _check_rate_limits(self, client_key: str, current_time: datetime) -> Optional[Dict[str, Any]]:
        """Check if request exceeds rate limits."""
        # Clean old requests
        self._clean_old_requests(client_key, current_time)

        # Check burst limit
        if self.burst_counts[client_key] >= self.burst_limit:
            return {
                "exceeded": True,
                "limit_type": "burst",
                "retry_after": 60,
                "message": "Burst rate limit exceeded"
            }

        # Check minute limit
        if len(self.requests_minute[client_key]) >= self.requests_per_minute:
            oldest_request = self.requests_minute[client_key][0]
            retry_after = 60 - (current_time - oldest_request).seconds
            return {
                "exceeded": True,
                "limit_type": "minute",
                "retry_after": max(1, retry_after),
                "message": "Rate limit exceeded"
            }

        # Check hour limit
        if len(self.requests_hour[client_key]) >= self.requests_per_hour:
            oldest_request = self.requests_hour[client_key][0]
            retry_after = 3600 - (current_time - oldest_request).seconds
            return {
                "exceeded": True,
                "limit_type": "hour",
                "retry_after": max(60, retry_after),
                "message": "Hourly rate limit exceeded"
            }

        return None

    def _record_request(self, client_key: str, current_time: datetime) -> None:
        """Record a successful request."""
        self.requests_minute[client_key].append(current_time)
        self.requests_hour[client_key].append(current_time)
        self.burst_counts[client_key] += 1

    async def check_rate_limit(self, request: Request, call_next):
        """
        Middleware function to check and enforce rate limits.

        Args:
            request: FastAPI request object
            call_next: Next middleware/route handler

        Returns:
            Response from next handler or rate limit response
        """
        current_time = datetime.now()
        client_key = self._get_client_key(request)

        # Check rate limits
        limit_check = self._check_rate_limits(client_key, current_time)
        if limit_check:
            logger.warning(f"Rate limit exceeded for {client_key}: {limit_check['limit_type']}")

            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate Limit Exceeded",
                    "message": limit_check["message"],
                    "retry_after": limit_check["retry_after"],
                    "limit_type": limit_check["limit_type"]
                },
                headers={
                    "Retry-After": str(limit_check["retry_after"]),
                    "X-RateLimit-Type": limit_check["limit_type"]
                }
            )

        # Record the request
        self._record_request(client_key, current_time)

        # Add rate limit headers to response
        response = await call_next(request)

        # Add headers showing current usage
        response.headers["X-RateLimit-Minute"] = f"{len(self.requests_minute[client_key])}/{self.requests_per_minute}"
        response.headers["X-RateLimit-Hour"] = f"{len(self.requests_hour[client_key])}/{self.requests_per_hour}"
        response.headers["X-RateLimit-Burst"] = f"{self.burst_counts[client_key]}/{self.burst_limit}"

        return response

    def get_client_stats(self, client_key: str) -> Dict[str, Any]:
        """Get rate limiting statistics for a client."""
        current_time = datetime.now()
        self._clean_old_requests(client_key, current_time)

        return {
            "minute_usage": len(self.requests_minute[client_key]),
            "minute_limit": self.requests_per_minute,
            "hour_usage": len(self.requests_hour[client_key]),
            "hour_limit": self.requests_per_hour,
            "burst_usage": self.burst_counts[client_key],
            "burst_limit": self.burst_limit
        }


# Global rate limiter instance
rate_limiter = RateLimiter()
