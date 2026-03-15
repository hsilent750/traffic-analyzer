"""
Cache Integration Examples for Traffic Analyzer
Shows how to integrate caching with FastAPI endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_role
from app.cache import cache_result, cache_invalidate, invalidate_cache_pattern
from app.database.mongo import get_db
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/traffic", tags=["traffic"])


# Example 1: Cache frequently accessed KPI data
@router.get("/kpi/summary")
@cache_result(ttl_seconds=300, key_prefix="kpi")
async def get_kpi_summary(db=Depends(get_db), current_user=Depends(get_current_user)):
    """
    Get KPI summary with 5-minute cache
    
    This endpoint will:
    1. Return cached result if available (< 5 minutes old)
    2. Query database only on cache miss
    3. Store result for 5 minutes
    
    Cache invalidated when new records are added/updated
    """
    
    traffic_collection = db["traffic_records"]
    
    # Aggregate statistics
    pipeline = [
        {
            "$group": {
                "_id": None,
                "avg_speed": {"$avg": "$average_speed"},
                "total_vehicles": {"$sum": "$vehicle_count"},
                "avg_congestion": {"$avg": "$congestion_level"},
                "record_count": {"$sum": 1}
            }
        }
    ]
    
    result = list(traffic_collection.aggregate(pipeline))
    
    if not result:
        return {
            "avg_speed": 0,
            "total_vehicles": 0,
            "avg_congestion": 0,
            "record_count": 0
        }
    
    return result[0]


# Example 2: Cache road statistics with longer TTL
@router.get("/roads/{road_id}/statistics")
@cache_result(ttl_seconds=600, key_prefix="road_stats")
async def get_road_statistics(
    road_id: str,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get road statistics with 10-minute cache
    Useful for analytics dashboard
    """
    
    traffic_collection = db["traffic_records"]
    
    pipeline = [
        {"$match": {"road_id": road_id}},
        {
            "$group": {
                "_id": "$road_id",
                "total_records": {"$sum": 1},
                "avg_speed": {"$avg": "$average_speed"},
                "max_vehicles": {"$max": "$vehicle_count"},
                "min_vehicles": {"$min": "$vehicle_count"},
                "incidents": {
                    "$sum": {
                        "$cond": [{"$ne": ["$incident_type", "none"]}, 1, 0]
                    }
                }
            }
        }
    ]
    
    result = list(traffic_collection.aggregate(pipeline))
    
    if not result:
        raise HTTPException(status_code=404, detail="Road not found")
    
    return result[0]


# Example 3: Cache with automatic invalidation on create
@router.post("/records")
@cache_invalidate(pattern="kpi:*")  # Invalidates KPI cache
async def create_traffic_record(
    record_data: dict,
    db=Depends(get_db),
    current_user=Depends(require_role(["admin", "operator"]))
):
    """
    Create new traffic record
    
    Automatically invalidates:
    - KPI summary cache (affected by new record)
    - Road statistics cache (affected by new record)
    """
    
    traffic_collection = db["traffic_records"]
    
    # Insert record
    result = await traffic_collection.insert_one(record_data)
    
    # Manually invalidate road-specific cache
    if "road_id" in record_data:
        invalidate_cache_pattern(f"road_stats:get_road_statistics:{record_data['road_id']}")
    
    return {"id": str(result.inserted_id), **record_data}


# Example 4: Cache forecast data (usually expensive computation)
@router.get("/forecast/roads/{road_id}/summary")
@cache_result(ttl_seconds=3600, key_prefix="forecast")
async def get_forecast_summary(
    road_id: str,
    db=Depends(get_db),
    current_user=Depends(require_role(["analyst", "admin"]))
):
    """
    Get forecast summary with 1-hour cache
    
    Forecasting is computationally expensive, so longer cache is appropriate.
    Cache is automatically computed on first request, then reused for 1 hour.
    """
    
    traffic_collection = db["traffic_records"]
    
    # Get last 30 days of data for forecasting
    from datetime import datetime, timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=30)
    
    records = await traffic_collection.find(
        {
            "road_id": road_id,
            "timestamp": {"$gte": cutoff_date}
        }
    ).to_list(None)
    
    if not records or len(records) < 5:
        raise HTTPException(status_code=400, detail="Insufficient data for forecast")
    
    # Simplified forecast calculation
    from app.traffic.forecast import simple_linear_regression
    import numpy as np
    
    dates = [r["timestamp"] for r in records]
    vehicles = [r["vehicle_count"] for r in records]
    
    x = np.arange(len(vehicles))
    y = np.array(vehicles)
    
    slope, intercept = simple_linear_regression(x, y)
    
    # Forecast next 7 days
    future_x = np.arange(len(vehicles), len(vehicles) + 7)
    forecast = slope * future_x + intercept
    
    return {
        "road_id": road_id,
        "trend": "increasing" if slope > 0 else "decreasing",
        "slope": float(slope),
        "forecast_7days": forecast.tolist(),
        "confidence": 0.85 if len(records) > 30 else 0.65
    }


# Example 5: Cache with role-based access
@router.get("/analytics/dashboard")
@cache_result(ttl_seconds=180, key_prefix="dashboard")
async def get_analytics_dashboard(
    db=Depends(get_db),
    current_user=Depends(require_role(["analyst", "admin"]))
):
    """
    Get complete analytics dashboard with 3-minute cache
    Only available to analysts and admins
    """
    
    roads_collection = db["roads"]
    traffic_collection = db["traffic_records"]
    
    # Get all roads
    roads = await roads_collection.find({}).to_list(None)
    
    # Get traffic summary
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_records": {"$sum": 1},
                "avg_speed": {"$avg": "$average_speed"},
                "avg_congestion": {"$avg": "$congestion_level"}
            }
        }
    ]
    
    traffic_summary = list(traffic_collection.aggregate(pipeline))
    
    return {
        "roads_count": len(roads),
        "traffic_summary": traffic_summary[0] if traffic_summary else {},
        "timestamp": datetime.utcnow().isoformat()
    }


# Cache management endpoints (admin only)
@router.get("/cache/info")
async def get_cache_info(current_user=Depends(require_role(["admin"]))):
    """Get cache statistics and status"""
    from app.cache import get_cache_info
    return get_cache_info()


@router.post("/cache/clear")
async def clear_cache(current_user=Depends(require_role(["admin"]))):
    """Clear entire cache"""
    from app.cache import clear_cache
    success = clear_cache()
    return {"success": success, "message": "Cache cleared" if success else "Cache unavailable"}


@router.post("/cache/invalidate/{pattern}")
async def invalidate_cache_endpoint(
    pattern: str,
    current_user=Depends(require_role(["admin"]))
):
    """Invalidate cache keys matching pattern"""
    from app.cache import invalidate_cache_pattern
    count = invalidate_cache_pattern(f"{pattern}*")
    return {"success": True, "invalidated_keys": count}


# Integration notes:
# ==================
#
# 1. To use this module in your FastAPI app:
#    
#    from fastapi import FastAPI
#    from app.cache import CacheClient
#    from app.traffic.cache_examples import router as cache_router
#    
#    app = FastAPI()
#    
#    # Initialize cache on startup
#    @app.on_event("startup")
#    async def startup():
#        CacheClient.get_instance("localhost", 6379, 0)
#    
#    # Include cache routes
#    app.include_router(cache_router)
#
# 2. Docker Compose addition for Redis:
#
#    redis:
#      image: redis:7-alpine
#      container_name: traffic_analyzer_redis
#      ports:
#        - "6379:6379"
#      volumes:
#        - redis_data:/data
#      networks:
#        - traffic_analyzer_network
#      depends_on:
#        - mongo
#
# 3. Environment variable in docker-compose.yml:
#
#    backend:
#      environment:
#        REDIS_URL: redis://redis:6379
#        CACHE_TTL: "300"
#
# 4. Performance improvement expected:
#
#    Without Cache:
#    - KPI summary: 200-500ms (database aggregation)
#    - With Cache: 5-10ms (Redis lookup)
#    - Improvement: 20-100x faster
#
#    For 1000 req/sec:
#    - Without cache: 200-500 database queries/sec
#    - With cache (50% TTL hits): 100-250 database queries/sec
#    - Reduction: 50-75% less database load
#
# 5. Cache invalidation strategy:
#
#    - Short TTL (3-5 min): Real-time dashboards, frequently changing data
#    - Medium TTL (10-30 min): Statistics, analytics
#    - Long TTL (1+ hour): Forecast, historical data
#    - Manual invalidation: On create/update/delete operations
#
from datetime import datetime
