"""
CORS Configuration
Strict CORS settings for production security
"""

from fastapi.middleware.cors import CORSMiddleware
import os
from typing import List


def get_allowed_origins() -> List[str]:
    """Get list of allowed CORS origins from environment"""
    
    # Development origins
    dev_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    
    # Production origins
    prod_origins = [
        "https://traffic-analyzer.example.com",
        "https://www.traffic-analyzer.example.com",
    ]
    
    # Get environment
    environment = os.getenv("ENVIRONMENT", "development")
    
    if environment == "production":
        # Only production origins in production
        return prod_origins
    else:
        # Development + production in non-prod
        return dev_origins + prod_origins


def configure_cors(app):
    """Configure CORS middleware with strict settings"""
    
    allowed_origins = get_allowed_origins()
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "Content-Type",
            "Authorization",
            "Accept",
            "Origin",
            "User-Agent",
            "DNT",
            "Cache-Control",
            "X-Requested-With",
        ],
        expose_headers=[
            "Content-Type",
            "X-RateLimit-Limit",
            "X-RateLimit-Remaining",
            "X-RateLimit-Reset",
            "X-Total-Count",
            "Link",
        ],
        max_age=600,  # 10 minutes cache
    )


# CORS Security Best Practices
CORS_CONFIG = {
    "allow_credentials": True,  # Allow cookies/auth headers
    "allow_methods": ["GET", "POST", "PUT", "DELETE"],  # Restrict methods
    "allow_headers": [
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
    ],
    "max_age": 600,  # Cache preflight for 10 minutes
    "expose_headers": [
        "X-RateLimit-Limit",
        "X-RateLimit-Remaining",
    ],
}

if __name__ == "__main__":
    print("Allowed CORS Origins:")
    for origin in get_allowed_origins():
        print(f"  - {origin}")
