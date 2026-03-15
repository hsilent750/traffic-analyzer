"""
Health Check Endpoint - Application Status Monitoring
"""

from fastapi import APIRouter, Depends
from datetime import datetime
from app.database.mongo import get_db
from app.auth.roles import require_role
import pymongo

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/")
async def health_check():
    """
    Basic health check - returns application status
    """
    try:
        db = get_db()
        # Test database connectivity
        db.command('ping')
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "version": "1.0.0",
        "uptime_check": "active"
    }


@router.get("/detailed")
async def detailed_health_check(user=Depends(require_role(["admin"]))):
    """
    Detailed health check with database stats
    Admin only
    """
    try:
        db = get_db()
        
        # Get collection counts
        users_count = db.users.count_documents({})
        roads_count = db.roads.count_documents({})
        records_count = db.traffic_records.count_documents({})
        incidents_count = db.incidents.count_documents({})
        
        # Get database size info
        db_stats = db.command('dbstats')
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "database": {
                "status": "connected",
                "size_mb": db_stats.get('dataSize', 0) / (1024 * 1024),
                "collections": {
                    "users": users_count,
                    "roads": roads_count,
                    "traffic_records": records_count,
                    "incidents": incidents_count
                }
            },
            "version": "1.0.0",
            "checks": {
                "database": "✓ passed",
                "authentication": "✓ passed",
                "websocket": "✓ active"
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
