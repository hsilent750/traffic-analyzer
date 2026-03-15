"""
Analytics Endpoints for Traffic Analyzer
Provides aggregated traffic data for dashboard and visualization
"""

from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from app.auth.dependencies import get_current_user, require_role
from app.database.mongo import get_db
from app.cache import cache_result
import numpy as np

router = APIRouter(prefix="/api/traffic/analytics", tags=["analytics"])


@router.get("/congestion")
@cache_result(ttl_seconds=300, key_prefix="analytics_congestion")
async def get_congestion_data(
    hours: int = 24,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get congestion data for the specified time period

    Args:
        hours: Number of hours of historical data to return (default: 24)

    Returns:
        List of congestion records with timestamps

    Example response:
        [
            {
                "timestamp": "2026-02-28T10:00:00",
                "congestion_level": 45,
                "vehicle_count": 150,
                "average_speed": 42.5
            }
        ]
    """

    traffic_collection = db["traffic_records"]
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)

    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time}
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%dT%H:00:00",
                        "date": "$timestamp"
                    }
                },
                "congestion_level": {"$avg": "$congestion_level"},
                "vehicle_count": {"$avg": "$vehicle_count"},
                "average_speed": {"$avg": "$average_speed"},
                "record_count": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    results = list(traffic_collection.aggregate(pipeline))

    # Transform results
    return [
        {
            "timestamp": r["_id"],
            "congestion_level": round(r["congestion_level"], 2),
            "vehicle_count": round(r["vehicle_count"]),
            "average_speed": round(r["average_speed"], 2),
            "record_count": r["record_count"]
        }
        for r in results
    ]


@router.get("/peak-hours")
@cache_result(ttl_seconds=600, key_prefix="peak_hours")
async def get_peak_hours(
    days: int = 7,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Analyze peak traffic hours

    Args:
        days: Number of days to analyze (default: 7)

    Returns:
        Peak hour analysis with hourly distribution

    Example response:
        {
            "peak_hour": "08:00",
            "hourly_distribution": [
                {"hour": "00:00", "congestion": 20, "vehicle_count": 50},
                {"hour": "08:00", "congestion": 85, "vehicle_count": 450}
            ]
        }
    """

    traffic_collection = db["traffic_records"]
    cutoff_time = datetime.utcnow() - timedelta(days=days)

    # Get hourly aggregation
    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time}
            }
        },
        {
            "$group": {
                "_id": {
                    "$hour": "$timestamp"
                },
                "congestion": {"$avg": "$congestion_level"},
                "vehicle_count": {"$avg": "$vehicle_count"},
                "record_count": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    results = list(traffic_collection.aggregate(pipeline))

    # Find peak hour
    peak_hour_data = max(results, key=lambda x: x["congestion"]) if results else None
    peak_hour = f"{peak_hour_data['_id']:02d}:00" if peak_hour_data else "N/A"

    # Format hourly distribution
    hourly_distribution = [
        {
            "hour": f"{r['_id']:02d}:00",
            "congestion": round(r["congestion"], 2),
            "vehicle_count": round(r["vehicle_count"]),
            "record_count": r["record_count"]
        }
        for r in results
    ]

    return {
        "peak_hour": peak_hour,
        "hourly_distribution": hourly_distribution,
        "analysis_period_days": days
    }


@router.get("/roads/statistics")
@cache_result(ttl_seconds=600, key_prefix="road_statistics")
async def get_roads_statistics(
    limit: int = 20,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get comprehensive statistics for each road

    Args:
        limit: Maximum number of roads to return (default: 20)

    Returns:
        List of roads with aggregated statistics

    Example response:
        [
            {
                "_id": "road_1",
                "name": "Mombasa Road",
                "avg_speed": 45.5,
                "avg_congestion": 35.2,
                "max_vehicles": 500,
                "incidents": 3,
                "total_records": 150
            }
        ]
    """

    traffic_collection = db["traffic_records"]
    roads_collection = db["roads"]

    # Get all roads
    roads = await roads_collection.find({}).to_list(None)

    # Aggregate traffic data per road
    pipeline = [
        {
            "$group": {
                "_id": "$road_id",
                "avg_speed": {"$avg": "$average_speed"},
                "avg_congestion": {"$avg": "$congestion_level"},
                "max_vehicles": {"$max": "$vehicle_count"},
                "min_vehicles": {"$min": "$vehicle_count"},
                "incidents": {
                    "$sum": {
                        "$cond": [{"$ne": ["$incident_type", None]}, 1, 0]
                    }
                },
                "total_records": {"$sum": 1}
            }
        },
        {
            "$sort": {"total_records": -1}
        },
        {
            "$limit": limit
        }
    ]

    traffic_stats = {r["_id"]: r for r in list(traffic_collection.aggregate(pipeline))}

    # Combine with road info
    results = []
    for road in roads[:limit]:
        road_id = str(road["_id"])
        stats = traffic_stats.get(road_id, {})

        results.append({
            "_id": road_id,
            "name": road.get("name", "Unknown"),
            "location": road.get("location", ""),
            "road_type": road.get("road_type", ""),
            "avg_speed": round(stats.get("avg_speed", 0), 2),
            "avg_congestion": round(stats.get("avg_congestion", 0), 2),
            "max_vehicles": stats.get("max_vehicles", 0),
            "min_vehicles": stats.get("min_vehicles", 0),
            "incidents": stats.get("incidents", 0),
            "total_records": stats.get("total_records", 0)
        })

    return results


@router.get("/daily-trend")
@cache_result(ttl_seconds=3600, key_prefix="daily_trend")
async def get_daily_trend(
    days: int = 30,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get daily trend analysis for traffic metrics

    Args:
        days: Number of days to analyze (default: 30)

    Returns:
        Daily aggregated metrics showing trends
    """

    traffic_collection = db["traffic_records"]
    cutoff_time = datetime.utcnow() - timedelta(days=days)

    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time}
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": "$timestamp"
                    }
                },
                "avg_speed": {"$avg": "$average_speed"},
                "avg_congestion": {"$avg": "$congestion_level"},
                "total_vehicles": {"$sum": "$vehicle_count"},
                "incidents": {
                    "$sum": {
                        "$cond": [{"$ne": ["$incident_type", None]}, 1, 0]
                    }
                },
                "record_count": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    results = list(traffic_collection.aggregate(pipeline))

    return [
        {
            "date": r["_id"],
            "avg_speed": round(r["avg_speed"], 2),
            "avg_congestion": round(r["avg_congestion"], 2),
            "total_vehicles": r["total_vehicles"],
            "incidents": r["incidents"],
            "record_count": r["record_count"]
        }
        for r in results
    ]


@router.get("/incident-analysis")
@cache_result(ttl_seconds=300, key_prefix="incident_analysis")
async def get_incident_analysis(
    days: int = 7,
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Analyze incident patterns and hotspots

    Args:
        days: Number of days to analyze (default: 7)

    Returns:
        Incident statistics by type and location
    """

    traffic_collection = db["traffic_records"]
    roads_collection = db["roads"]

    cutoff_time = datetime.utcnow() - timedelta(days=days)

    # Get incidents by type
    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time},
                "incident_type": {"$ne": None}
            }
        },
        {
            "$group": {
                "_id": "$incident_type",
                "count": {"$sum": 1},
                "roads_affected": {"$addToSet": "$road_id"}
            }
        },
        {
            "$sort": {"count": -1}
        }
    ]

    incidents_by_type = list(traffic_collection.aggregate(pipeline))

    # Get incidents by road
    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time},
                "incident_type": {"$ne": None}
            }
        },
        {
            "$group": {
                "_id": "$road_id",
                "incident_count": {"$sum": 1},
                "types": {"$push": "$incident_type"}
            }
        },
        {
            "$sort": {"incident_count": -1}
        },
        {
            "$limit": 10
        }
    ]

    incidents_by_road = list(traffic_collection.aggregate(pipeline))

    # Get road info for top incident roads
    road_map = {}
    for road in await roads_collection.find({}).to_list(None):
        road_map[str(road["_id"])] = road.get("name", "Unknown")

    incidents_by_road_formatted = [
        {
            "road_id": str(i["_id"]),
            "road_name": road_map.get(str(i["_id"]), "Unknown"),
            "incident_count": i["incident_count"],
            "incident_types": list(set(i["types"]))
        }
        for i in incidents_by_road
    ]

    return {
        "analysis_period_days": days,
        "incidents_by_type": [
            {
                "type": i["_id"],
                "count": i["count"],
                "roads_affected": len(i["roads_affected"])
            }
            for i in incidents_by_type
        ],
        "top_incident_roads": incidents_by_road_formatted,
        "total_incidents": sum(i["count"] for i in incidents_by_type)
    }


@router.get("/congestion-heatmap")
@cache_result(ttl_seconds=600, key_prefix="congestion_heatmap")
async def get_congestion_heatmap(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get congestion heatmap data (hour x day of week)

    Returns:
        2D matrix of congestion levels by hour and day

    Example response:
        {
            "hours": ["00:00", "01:00", ...],
            "days": ["Monday", "Tuesday", ...],
            "data": [[10, 15, 12, ...], ...]
        }
    """

    traffic_collection = db["traffic_records"]
    cutoff_time = datetime.utcnow() - timedelta(days=30)

    # Get congestion by hour and day of week
    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": cutoff_time}
            }
        },
        {
            "$group": {
                "_id": {
                    "hour": {"$hour": "$timestamp"},
                    "day": {"$dayOfWeek": "$timestamp"}
                },
                "avg_congestion": {"$avg": "$congestion_level"},
                "record_count": {"$sum": 1}
            }
        }
    ]

    results = list(traffic_collection.aggregate(pipeline))

    # Organize into 2D matrix
    hours = list(range(24))
    days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    # Initialize matrix with zeros
    heatmap_data = [[0 for _ in range(24)] for _ in range(7)]

    # Fill in data
    for result in results:
        hour = result["_id"]["hour"]
        day = result["_id"]["day"] - 1  # MongoDB's day is 1-indexed
        if 0 <= day < 7 and 0 <= hour < 24:
            heatmap_data[day][hour] = round(result["avg_congestion"], 1)

    return {
        "hours": [f"{h:02d}:00" for h in hours],
        "days": days,
        "data": heatmap_data,
        "analysis_period_days": 30
    }


@router.get("/performance-summary")
@cache_result(ttl_seconds=180, key_prefix="performance_summary")
async def get_performance_summary(
    db=Depends(get_db),
    current_user=Depends(get_current_user)
):
    """
    Get overall traffic network performance summary

    Returns:
        Key performance indicators and health status
    """

    traffic_collection = db["traffic_records"]
    roads_collection = db["roads"]

    # Current hour data
    cutoff_time = datetime.utcnow() - timedelta(hours=1)

    current_stats = list(traffic_collection.aggregate([
        {
            "$match": {"timestamp": {"$gte": cutoff_time}}
        },
        {
            "$group": {
                "_id": None,
                "avg_congestion": {"$avg": "$congestion_level"},
                "avg_speed": {"$avg": "$average_speed"},
                "total_vehicles": {"$sum": "$vehicle_count"},
                "record_count": {"$sum": 1}
            }
        }
    ]))[0] if traffic_collection else {}

    # Count roads
    roads_count = await roads_collection.count_documents({})

    # Health status
    avg_congestion = current_stats.get("avg_congestion", 0)
    if avg_congestion < 30:
        status = "Healthy"
        status_emoji = "✅"
    elif avg_congestion < 60:
        status = "Moderate Congestion"
        status_emoji = "⚠️"
    else:
        status = "Severe Congestion"
        status_emoji = "🔴"

    return {
        "status": status,
        "status_emoji": status_emoji,
        "avg_congestion": round(current_stats.get("avg_congestion", 0), 2),
        "avg_speed": round(current_stats.get("avg_speed", 0), 2),
        "total_vehicles": current_stats.get("total_vehicles", 0),
        "roads_monitored": roads_count,
        "timestamp": datetime.utcnow().isoformat()
    }
@router.get("/admin-data")
async def get_admin_data(user=Depends(require_role("admin"))):
    return {"message": "Hello Admin!"}
