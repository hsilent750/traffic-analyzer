from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import logging
import os
from datetime import datetime

from app.users.router import router as user_router
from app.traffic.router import router as traffic_router
from app.traffic.analytics import router as analytics_router
from app.websocket.router import router as ws_router
from app.cors_config import configure_cors, get_allowed_origins
from app.rate_limiter import rate_limit_middleware
from app.security import SECURITY_HEADERS
from app.openapi_schema import API_TAGS_METADATA

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app with security settings
app = FastAPI(
    title="Nairobi Traffic & Public Transport Analyzer 🚦",
    description="""
    The Traffic Analyzer API provides endpoints for managing roads, logging traffic data,
    retrieving analytics, and forecasting congestion.  
    **Authentication** is performed with JWT tokens; obtain a token via `/api/users/login`.  
    Rate limits are applied per IP and endpoint (see `X-RateLimit-*` headers in responses).

    For detailed interactive documentation visit `/api/docs` (Swagger) or `/api/redoc` (ReDoc).
    
    ## Features
    - **Real-time Traffic Monitoring**: Live traffic data collection and aggregation
    - **Predictive Analytics**: 7-day vehicle count and congestion forecasting
    - **Historical Analysis**: Detailed traffic patterns and peak hour identification
    - **Incident Tracking**: Monitor accidents, police checks, and other incidents
    - **Role-Based Access**: Granular permission control (public, analyst, operator, admin)
    - **Security**: JWT authentication, rate limiting, OWASP security headers
    - **API Documentation**: Interactive Swagger UI and ReDoc documentation
    
    ## Quick Start
    1. Register: `POST /api/users/register`
    2. Login: `POST /api/users/login`
    3. Get roads: `GET /api/traffic/roads`
    4. Create record: `POST /api/traffic/records`
    5. View analytics: `GET /api/traffic/analytics/congestion`
    """,
    version="1.0.0",
    docs_url="/api/docs",  # Swagger UI at /api/docs
    redoc_url="/api/redoc",  # ReDoc at /api/redoc
    openapi_url="/api/openapi.json",  # OpenAPI schema
    openapi_tags=API_TAGS_METADATA,  # Tag documentation
    contact={
        "name": "Project Maintainer",
        "email": "maintainer@example.com",
        "url": "https://github.com/username/traffic-analyzer"
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# ============================================
# SECURITY MIDDLEWARE
# ============================================

# 1. Trusted host middleware - Only allow requests from trusted hosts
trusted_hosts = get_allowed_origins() + ["localhost", "127.0.0.1"]
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=trusted_hosts,
    www_redirect=True
)

# 2. CORS middleware - Strict CORS configuration
configure_cors(app)

# 3. Rate limiting middleware
app.middleware("http")(rate_limit_middleware)


# ============================================
# SECURITY HEADERS MIDDLEWARE
# ============================================

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    
    # Add security headers
    for header_name, header_value in SECURITY_HEADERS.items():
        response.headers[header_name] = header_value
    
    return response


# ============================================
# ERROR HANDLING MIDDLEWARE
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for security"""
    logger.error(f"Unhandled exception: {str(exc)}")
    
    # Don't leak internal error details in production
    environment = os.getenv("ENVIRONMENT", "development")
    
    if environment == "production":
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )
    else:
        return JSONResponse(
            status_code=500,
            content={"detail": str(exc)}
        )


# ============================================
# ROUTERS
# ============================================

app.include_router(traffic_router, prefix="/api", tags=["Traffic"])
app.include_router(analytics_router, prefix="/api", tags=["Analytics"])
app.include_router(user_router, prefix="/api", tags=["Users"])
app.include_router(ws_router, tags=["WebSocket"])


# ============================================
# HEALTH CHECK
# ============================================

@app.get("/")
def root():
    """Root endpoint - health check"""
    return {
        "status": "Backend running successfully 🟢",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development")
    }


@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": str(datetime.now())
    }


# ============================================
# STARTUP AND SHUTDOWN EVENTS
# ============================================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("🚀 Application startup - Security features enabled")
    logger.info(f"CORS Origins: {get_allowed_origins()}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("🛑 Application shutdown")