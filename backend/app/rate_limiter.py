"""
Rate Limiting Middleware
Implements per-IP rate limiting to prevent abuse and DoS attacks
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import asyncio
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Simple in-memory rate limiter using sliding window"""
    
    def __init__(self):
        # {ip_address: [(timestamp, count), ...]}
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = asyncio.Lock()
    
    async def is_allowed(self, ip_address: str, max_requests: int = 60, window_seconds: int = 60) -> bool:
        """
        Check if request from IP is allowed
        
        Args:
            ip_address: Client IP address
            max_requests: Maximum requests allowed in window
            window_seconds: Time window in seconds
        
        Returns:
            True if request is allowed, False if rate limited
        """
        async with self.lock:
            now = datetime.now()
            window_start = now - timedelta(seconds=window_seconds)
            
            # Get existing requests for this IP
            if ip_address not in self.requests:
                self.requests[ip_address] = []
            
            # Filter out old requests outside the window
            self.requests[ip_address] = [
                req_time for req_time in self.requests[ip_address]
                if req_time > window_start
            ]
            
            # Check if limit exceeded
            if len(self.requests[ip_address]) >= max_requests:
                logger.warning(f"Rate limit exceeded for IP: {ip_address}")
                return False
            
            # Add current request
            self.requests[ip_address].append(now)
            return True
    
    async def get_request_count(self, ip_address: str, window_seconds: int = 60) -> int:
        """Get number of requests from IP in current window"""
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        if ip_address not in self.requests:
            return 0
        
        return sum(1 for req_time in self.requests[ip_address] if req_time > window_start)
    
    async def cleanup_old_entries(self, retention_hours: int = 24):
        """Remove old entries to prevent memory leak"""
        async with self.lock:
            now = datetime.now()
            cutoff = now - timedelta(hours=retention_hours)
            
            for ip_address in list(self.requests.keys()):
                self.requests[ip_address] = [
                    req_time for req_time in self.requests[ip_address]
                    if req_time > cutoff
                ]
                
                # Remove IP if no recent requests
                if not self.requests[ip_address]:
                    del self.requests[ip_address]


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_middleware(request: Request, call_next):
    """
    FastAPI middleware for rate limiting
    
    Usage in main.py:
        app.middleware("http")(rate_limit_middleware)
    """
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"

    # Allow CORS preflight requests through without counting
    if request.method and request.method.upper() == "OPTIONS":
        return await call_next(request)
    
    # Determine rate limit based on endpoint
    endpoint = request.url.path
    if any(auth_path in endpoint for auth_path in ["/auth", "/login", "/register"]):
        limit = 30  # Auth endpoints: 30 requests per minute (raised for testing)
    elif any(export_path in endpoint for export_path in ["/export", "/download"]):
        limit = 10  # Export endpoints: 10 requests per minute
    else:
        limit = 60  # General endpoints: 60 requests per minute
    
    # Check rate limit
    if not await rate_limiter.is_allowed(client_ip, max_requests=limit):
        return JSONResponse(
            status_code=429,
            content={
                "detail": "Rate limit exceeded. Please try again later.",
                "retry_after": 60
            },
            headers={"Retry-After": "60"}
        )
    
    # Process request
    response = await call_next(request)
    
    # Add rate limit headers to response
    remaining = limit - await rate_limiter.get_request_count(client_ip)
    response.headers["X-RateLimit-Limit"] = str(limit)
    response.headers["X-RateLimit-Remaining"] = str(max(0, remaining))
    response.headers["X-RateLimit-Reset"] = str(int((datetime.now() + timedelta(minutes=1)).timestamp()))
    
    return response


class EndpointRateLimiter:
    """Per-endpoint rate limiter decorator"""
    
    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
    
    async def __call__(self, request: Request):
        """Check rate limit for specific endpoint"""
        client_ip = request.client.host if request.client else "unknown"
        
        is_allowed = await rate_limiter.is_allowed(
            client_ip,
            max_requests=self.requests_per_minute,
            window_seconds=60
        )
        
        if not is_allowed:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": "60"}
            )


if __name__ == "__main__":
    import asyncio
    
    async def test_rate_limiter():
        limiter = RateLimiter()
        ip = "192.168.1.1"
        
        # Test within limit
        for i in range(5):
            allowed = await limiter.is_allowed(ip, max_requests=10)
            print(f"Request {i+1}: {'Allowed' if allowed else 'Blocked'}")
        
        # Test exceeding limit
        print("\nAfter exceeding limit:")
        for i in range(8):
            allowed = await limiter.is_allowed(ip, max_requests=10)
            count = await limiter.get_request_count(ip)
            print(f"Request {i+6}: {'Allowed' if allowed else 'Blocked'} (total: {count})")
    
    asyncio.run(test_rate_limiter())
