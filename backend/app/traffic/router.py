from fastapi import APIRouter, Depends, HTTPException
from app.database.mongo import get_db
from app.traffic.models import RoadCreate, RoadOut, IncidentCreate, IncidentOut
from app.auth.roles import require_role
from datetime import datetime
from app.traffic.models import TrafficRecordCreate, TrafficRecordOut
from app.websocket.manager import manager
from bson import ObjectId

router = APIRouter(prefix="/traffic", tags=["Traffic"])

# 🔐 Only admin can create roads
@router.post("/roads", response_model=RoadOut)
async def create_road(
    road: RoadCreate,
    user = Depends(require_role(["admin"]))
):
    db = get_db()
    roads = db.roads

    new_road = road.model_dump()  # if using Pydantic v2
    result = roads.insert_one(new_road)

    created_road = roads.find_one({"_id": result.inserted_id})
    await manager.broadcast({"type": "roads_updated"})

    return {
        "_id": str(created_road["_id"]),  # ✅ force string
        "name": created_road["name"],
        "location": created_road["location"],
        "road_type": created_road["road_type"],
    }

# 🌍 Anyone authenticated can view roads
@router.get("/roads", response_model=list[RoadOut])
def get_roads(user = Depends(require_role(["admin", "public", "operator", "analyst"]))):
    db = get_db()
    roads = db.roads.find()

    return [
        {
            "_id": str(r["_id"]),
            "name": r["name"],
            "location": r["location"],
            "road_type": r["road_type"]
        }
        for r in roads
    ]

# 🔧 update road metadata
@router.put("/roads/{road_id}", response_model=RoadOut)
async def update_road(
    road_id: str,
    road: RoadCreate,
    user = Depends(require_role(["admin"]))
):
    db = get_db()
    roads = db.roads

    existing = roads.find_one({"_id": ObjectId(road_id)})
    if not existing:
        raise HTTPException(status_code=404, detail="Road not found")

    update_doc = {
        "name": road.name,
        "location": road.location,
        "road_type": road.road_type,
    }
    roads.update_one({"_id": ObjectId(road_id)}, {"$set": update_doc})
    updated = roads.find_one({"_id": ObjectId(road_id)})
    await manager.broadcast({"type": "roads_updated"})
    return {
        "_id": str(updated["_id"]),
        "name": updated["name"],
        "location": updated["location"],
        "road_type": updated["road_type"],
    }

# 🗑️ delete a road
@router.delete("/roads/{road_id}", status_code=204)
async def delete_road(
    road_id: str,
    user = Depends(require_role(["admin"]))
):
    db = get_db()
    roads = db.roads

    result = roads.delete_one({"_id": ObjectId(road_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Road not found")
    await manager.broadcast({"type": "roads_updated"})
    return None

# 🔐 Only operator or admin can add traffic data
@router.post(
    "/records",
    response_model=TrafficRecordOut,
    summary="Create traffic record",
    description="Add a new traffic record for a road; congestion level computed automatically.",
    responses={
        200: {
            "description": "Traffic record created",
            "content": {
                "application/json": {
                    "example": {
                        "_id": "65a1c2c3d4e5f6g7h8i9j0k2",
                        "road_id": "65a1b2c3d4e5f6g7h8i9j0k1",
                        "vehicle_count": 150,
                        "average_speed": 45.5,
                        "congestion_level": "Medium",
                        "incident_type": None,
                        "timestamp": "2025-02-28T12:34:56"
                    }
                }
            }
        },
        400: {"description": "Validation error or road not found"}
    }
)
async def create_traffic_record(
    record: TrafficRecordCreate,
    user = Depends(require_role(["admin", "operator"]))
):
    db = get_db()
    roads = db.roads
    records = db.traffic_records

    # Validate road exists
    road = roads.find_one({"_id": ObjectId(record.road_id)})
    if not road:
        raise HTTPException(status_code=404, detail="Road not found")

    congestion = calculate_congestion(record.average_speed)
    # keep whatever incident_type user provides; congestion level is derived separately
    incident_type = record.incident_type if record.incident_type else None

    new_record = {
        "road_id": record.road_id,
        "vehicle_count": record.vehicle_count,
        "average_speed": record.average_speed,
        "congestion_level": congestion,
        "incident_type": incident_type,
        "timestamp": datetime.utcnow()
    }

    result = records.insert_one(new_record)
    created = records.find_one({"_id": result.inserted_id})
    await manager.broadcast({"type": "traffic_updated"})

    return {
        "_id": str(created["_id"]),
        "road_id": created["road_id"],
        "vehicle_count": created["vehicle_count"],
        "average_speed": created["average_speed"],
        "congestion_level": created["congestion_level"],
        "incident_type": created.get("incident_type"),
        "timestamp": created["timestamp"]
    }

# ✏️ update existing traffic record
@router.put("/records/{record_id}", response_model=TrafficRecordOut)
async def update_traffic_record(
    record_id: str,
    record: TrafficRecordCreate,
    user = Depends(require_role(["admin", "operator"]))
):
    db = get_db()
    records = db.traffic_records

    existing = records.find_one({"_id": ObjectId(record_id)})
    if not existing:
        raise HTTPException(status_code=404, detail="Record not found")

    congestion = calculate_congestion(record.average_speed)
    incident_type = record.incident_type if record.incident_type else None

    update_doc = {
        "vehicle_count": record.vehicle_count,
        "average_speed": record.average_speed,
        "congestion_level": congestion,
        "incident_type": incident_type,
    }

    records.update_one({"_id": ObjectId(record_id)}, {"$set": update_doc})
    updated = records.find_one({"_id": ObjectId(record_id)})
    await manager.broadcast({"type": "traffic_updated"})

    return {
        "_id": str(updated["_id"]),
        "road_id": updated["road_id"],
        "vehicle_count": updated["vehicle_count"],
        "average_speed": updated["average_speed"],
        "congestion_level": updated["congestion_level"],
        "incident_type": updated.get("incident_type"),
        "timestamp": updated["timestamp"],
    }

# 🗑️ delete traffic record
@router.delete("/records/{record_id}", status_code=204)
async def delete_traffic_record(
    record_id: str,
    user = Depends(require_role(["admin", "operator"]))
):
    db = get_db()
    records = db.traffic_records

    result = records.delete_one({"_id": ObjectId(record_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Record not found")
    await manager.broadcast({"type": "traffic_updated"})
    return None


# === Incidents endpoints ===
@router.post("/incidents", response_model=IncidentOut)
async def create_incident(incident: IncidentCreate, user = Depends(require_role(["admin", "operator"]))):
    db = get_db()
    incidents_col = db.incidents

    new_inc = {
        "latitude": incident.latitude,
        "longitude": incident.longitude,
        "incident_type": incident.incident_type,
        "description": incident.description,
        "reporter": str(user.get("_id")) if isinstance(user, dict) and user.get("_id") else None,
        "timestamp": datetime.utcnow()
    }

    result = incidents_col.insert_one(new_inc)
    created = incidents_col.find_one({"_id": result.inserted_id})

    # Notify clients
    await manager.broadcast({"type": "traffic_updated"})

    return {
        "_id": str(created["_id"]),
        "latitude": created["latitude"],
        "longitude": created["longitude"],
        "incident_type": created["incident_type"],
        "description": created.get("description"),
        "reporter": created.get("reporter"),
        "timestamp": created["timestamp"],
    }


@router.get("/incidents", response_model=list[IncidentOut])
def list_incidents(user = Depends(require_role(["admin", "public", "operator", "analyst"]))):
    db = get_db()
    incidents_col = db.incidents

    docs = incidents_col.find().sort("timestamp", -1)
    result = []
    for d in docs:
        result.append({
            "_id": str(d.get("_id")),
            "latitude": d.get("latitude"),
            "longitude": d.get("longitude"),
            "incident_type": d.get("incident_type"),
            "description": d.get("description"),
            "reporter": d.get("reporter"),
            "timestamp": d.get("timestamp"),
        })
    return result
# 📋 Get all traffic records
@router.get(
    "/records",
    response_model=list[TrafficRecordOut],
    summary="List traffic records",
    description="Retrieve all traffic records; supports filtering in the future.",
    responses={
        200: {
            "description": "Array of traffic record objects",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "_id": "65a1c2c3d4e5f6g7h8i9j0k2",
                            "road_id": "65a1b2c3d4e5f6g7h8i9j0k1",
                            "vehicle_count": 150,
                            "average_speed": 45.5,
                            "congestion_level": "Medium",
                            "incident_type": None,
                            "timestamp": "2025-02-28T12:34:56"
                        }
                    ]
                }
            }
        }
    }
)
def get_traffic_records(user = Depends(require_role(["admin", "public", "operator", "analyst"]))):
    db = get_db()
    records = db.traffic_records.find()

    return [
        {
            "_id": str(r["_id"]),
            "road_id": r["road_id"],
            "vehicle_count": r["vehicle_count"],
            "average_speed": r["average_speed"],
            "congestion_level": r["congestion_level"],
            "incident_type": r.get("incident_type"),
            "timestamp": r["timestamp"]
        }
        for r in records
    ]

def calculate_congestion(speed: float) -> str:
    if speed > 60:
        return "Low"
    elif speed >= 30:
        return "Medium"
    else:
        return "High"

# 📊 Get analytics for a specific road
@router.get(
    "/roads/{road_id}/analytics",
    summary="Road-specific analytics",
    description="Return aggregated statistics for a given road (average speed, total vehicles, record count). Requires authentication.",
    responses={
        200: {
            "description": "Analytics summary for road",
            "content": {
                "application/json": {
                    "example": {
                        "road_id": "65a1b2c3d4e5f6g7h8i9j0k1",
                        "average_speed": 52.3,
                        "total_vehicles": 18720,
                        "record_count": 354
                    }
                }
            }
        },
        404: {"description": "No traffic data found for the given road"}
    }
)
def get_road_analytics(
    road_id: str,
    user = Depends(require_role(["admin", "public", "operator", "analyst"]))
):
    db = get_db()
    records = db.traffic_records

    pipeline = [
        {
            "$match": {"road_id": road_id}
        },
        {
            "$group": {
                "_id": "$road_id",
                "average_speed": {"$avg": "$average_speed"},
                "total_vehicles": {"$sum": "$vehicle_count"},
                "record_count": {"$sum": 1}
            }
        }
    ]

    result = list(records.aggregate(pipeline))

    if not result:
        raise HTTPException(status_code=404, detail="No traffic data found")

    analytics = result[0]

    return {
        "road_id": road_id,
        "average_speed": round(analytics["average_speed"], 2),
        "total_vehicles": analytics["total_vehicles"],
        "record_count": analytics["record_count"]
    }

# 📈 Get KPI summary for entire system
@router.get(
    "/kpi/summary",
    summary="System KPI summary",
    description="High‑level key performance indicators across all roads (vehicles, speed, congestion).",
    responses={
        200: {
            "description": "KPI statistics",
            "content": {
                "application/json": {
                    "example": {
                        "total_vehicles": 23085,
                        "roads_monitored": 6,
                        "avg_speed": 48.53,
                        "incidents": 42,
                        "high_congestion_roads": 2,
                        "medium_congestion_roads": 3,
                        "low_congestion_roads": 1,
                        "accidents": 5,
                        "police_checks": 3,
                        "timestamp": "2025-02-28T12:00:00"}
                }
            }
        }
    }
)
def get_kpi_summary(user = Depends(require_role(["admin", "public", "operator", "analyst"]))):
    db = get_db()
    roads_col = db.roads
    records_col = db.traffic_records

    total_roads = roads_col.count_documents({})

    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_vehicles": {"$sum": "$vehicle_count"},
                "avg_speed": {"$avg": "$average_speed"},
                "high_congestion": {
                    "$sum": {"$cond": [{"$eq": ["$congestion_level", "High"]}, 1, 0]}
                },
                "medium_congestion": {
                    "$sum": {"$cond": [{"$eq": ["$congestion_level", "Medium"]}, 1, 0]}
                },
                "low_congestion": {
                    "$sum": {"$cond": [{"$eq": ["$congestion_level", "Low"]}, 1, 0]}
                },
                "accidents": {
                    "$sum": {"$cond": [{"$eq": ["$incident_type", "accident"]}, 1, 0]}
                },
                "police_checks": {
                    "$sum": {"$cond": [{"$eq": ["$incident_type", "police_check"]}, 1, 0]}
                }
            }
        }
    ]

    result = list(records_col.aggregate(pipeline))

    if not result:
        return {
            "total_vehicles": 0,
            "roads_monitored": total_roads,
            "avg_speed": 0,
            "incidents": 0,
            "high_congestion_roads": 0,
            "accidents": 0,
            "police_checks": 0,
            "timestamp": datetime.utcnow()
        }

    data = result[0]
    incidents_total = (
        data["high_congestion"] +
        (data.get("accidents", 0) or 0) +
        (data.get("police_checks", 0) or 0)
    )
    return {
        "total_vehicles": int(data["total_vehicles"]),
        "roads_monitored": total_roads,
        "avg_speed": round(data["avg_speed"], 2),
        "incidents": incidents_total,
        "high_congestion_roads": data["high_congestion"],
        "medium_congestion_roads": data["medium_congestion"],
        "low_congestion_roads": data["low_congestion"],
        "accidents": data.get("accidents", 0),
        "police_checks": data.get("police_checks", 0),
        "timestamp": datetime.utcnow()
    }

# 🌱 Seed mock data for testing
@router.post("/seed-data")
async def seed_mock_data(user = Depends(require_role(["admin"]))):
    import random
    db = get_db()
    roads_col = db.roads
    records_col = db.traffic_records

    # Clear existing data
    roads_col.delete_many({})
    records_col.delete_many({})

    # Create sample roads
    roads_data = [
        {"name": "Mombasa Road", "location": "-1.3032, 36.8845", "road_type": "highway"},
        {"name": "Thika Road", "location": "-1.2515, 36.8850", "road_type": "highway"},
        {"name": "Karen Road", "location": "-1.3220, 36.7360", "road_type": "urban"},
        {"name": "Waiyaki Way", "location": "-1.2616, 36.7881", "road_type": "urban"},
        {"name": "Ngong Road", "location": "-1.2920, 36.7600", "road_type": "urban"},
        {"name": "Nairobi Express", "location": "-1.2700, 36.8100", "road_type": "highway"},
    ]

    inserted_roads = roads_col.insert_many(roads_data)
    road_ids = inserted_roads.inserted_ids

    # Create traffic records for each road (including accident & police_check samples)
    incident_types = [None, None, None, "accident", "police_check"]  # mix of congestion-only and incidents
    record_count = 0
    for road_id in road_ids:
        for i in range(15):
            speed = random.uniform(15, 80)
            incident_type = random.choice(incident_types) if i % 3 == 0 else None
            records_col.insert_one({
                "road_id": str(road_id),
                "vehicle_count": random.randint(50, 500),
                "average_speed": speed,
                "congestion_level": calculate_congestion(speed),
                "incident_type": incident_type,
                "timestamp": datetime.utcnow()
            })
            record_count += 1

    await manager.broadcast({"type": "roads_updated"})
    await manager.broadcast({"type": "traffic_updated"})

    return {
        "status": "success",
        "roads_created": len(inserted_roads.inserted_ids),
        "records_created": record_count,
        "message": "Mock data seeded successfully"
    }
# 📊 Analytics: Get hourly traffic data
@router.get(
    "/analytics/hourly",
    summary="Hourly traffic breakdown",
    description="Returns vehicle counts and average speeds grouped by hour over the specified period. Query parameter `hours` defaults to 24.",
    responses={
        200: {
            "description": "List of hourly aggregates",
            "content": {
                "application/json": {
                    "example": [
                        {"hour": "00:00", "vehicles": 320, "avg_speed": 47.2, "incidents": 2},
                        {"hour": "01:00", "vehicles": 210, "avg_speed": 50.1, "incidents": 0}
                    ]
                }
            }
        }
    }
)
def get_hourly_analytics(
    hours: int = 24,
    start_date: str = None,
    end_date: str = None,
    user = Depends(require_role(["admin", "public", "operator", "analyst"]))
):
    from datetime import timedelta

    db = get_db()
    records_col = db.traffic_records

    # Calculate start time
    if start_date and end_date:
        try:
            start_time = datetime.fromisoformat(start_date)
            end_time = datetime.fromisoformat(end_date)
        except:
            start_time = datetime.utcnow() - timedelta(hours=hours)
            end_time = datetime.utcnow()
    else:
        start_time = datetime.utcnow() - timedelta(hours=hours)
        end_time = datetime.utcnow()

    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": start_time, "$lte": end_time}
            }
        },
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%H:%M",
                        "date": "$timestamp",
                        "timezone": "Africa/Nairobi"
                    }
                },
                "vehicles": {"$sum": "$vehicle_count"},
                "avg_speed": {"$avg": "$average_speed"},
                "total_records": {"$sum": 1},
                "high_congestion": {
                    "$sum": {
                        "$cond": [{"$eq": ["$congestion_level", "High"]}, 1, 0]
                    }
                }
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    result = list(records_col.aggregate(pipeline))

    # Format with hour labels
    formatted = [
        {
            "hour": r["_id"],
            "vehicles": int(r["vehicles"]),
            "avg_speed": round(r["avg_speed"], 2),
            "incidents": r["high_congestion"]
        }
        for r in result
    ]

    return formatted

# 📥 Export traffic data to CSV
@router.get("/export/csv")
def export_csv(
    start_date: str = None,
    end_date: str = None,
    user = Depends(require_role(["admin", "public", "operator", "analyst"]))
):
    from io import StringIO
    from datetime import datetime, timedelta

    db = get_db()
    records_col = db.traffic_records
    roads_col = db.roads

    # Parse dates
    try:
        start = datetime.fromisoformat(start_date) if start_date else datetime.utcnow() - timedelta(days=7)
        end = datetime.fromisoformat(end_date) if end_date else datetime.utcnow()
    except:
        start = datetime.utcnow() - timedelta(days=7)
        end = datetime.utcnow()

    # Query records in date range
    records = list(records_col.find({
        "timestamp": {"$gte": start, "$lte": end}
    }).sort("timestamp", -1))

    # Create road mapping
    roads = list(roads_col.find())
    road_map = {str(r["_id"]): r["name"] for r in roads}

    # Build CSV
    csv_buffer = StringIO()
    csv_buffer.write("Timestamp,Road,Vehicle Count,Average Speed (km/h),Congestion Level\n")

    for record in records:
        timestamp = record["timestamp"].isoformat()
        road_name = road_map.get(record["road_id"], "Unknown")
        vehicle_count = record["vehicle_count"]
        avg_speed = round(record["average_speed"], 2)
        congestion = record["congestion_level"]

        csv_buffer.write(f'{timestamp},"{road_name}",{vehicle_count},{avg_speed},{congestion}\n')

    csv_content = csv_buffer.getvalue()

    return {
        "filename": f"traffic_report_{start.date()}_to_{end.date()}.csv",
        "content": csv_content,
        "records_exported": len(records)
    }

# 📊 Get summary statistics for report
@router.get("/export/summary")
def get_export_summary(
    start_date: str = None,
    end_date: str = None,
    user = Depends(require_role(["admin", "public", "operator", "analyst"]))
):
    from datetime import datetime, timedelta

    db = get_db()
    records_col = db.traffic_records
    roads_col = db.roads

    # Parse dates
    try:
        start = datetime.fromisoformat(start_date) if start_date else datetime.utcnow() - timedelta(days=7)
        end = datetime.fromisoformat(end_date) if end_date else datetime.utcnow()
    except:
        start = datetime.utcnow() - timedelta(days=7)
        end = datetime.utcnow()

    pipeline = [
        {
            "$match": {
                "timestamp": {"$gte": start, "$lte": end}
            }
        },
        {
            "$group": {
                "_id": None,
                "total_records": {"$sum": 1},
                "total_vehicles": {"$sum": "$vehicle_count"},
                "avg_speed": {"$avg": "$average_speed"},
                "min_speed": {"$min": "$average_speed"},
                "max_speed": {"$max": "$average_speed"},
                "high_congestion_count": {
                    "$sum": {
                        "$cond": [{"$eq": ["$congestion_level", "High"]}, 1, 0]
                    }
                },
                "medium_congestion_count": {
                    "$sum": {
                        "$cond": [{"$eq": ["$congestion_level", "Medium"]}, 1, 0]
                    }
                },
                "low_congestion_count": {
                    "$sum": {
                        "$cond": [{"$eq": ["$congestion_level", "Low"]}, 1, 0]
                    }
                },
                "incident_count": {
                    "$sum": {
                        "$cond": [
                            {
                                "$and": [
                                    {"$ne": ["$incident_type", None]},
                                    {"$ne": ["$incident_type", "none"]}
                                ]
                            },
                            1,
                            0
                        ]
                    }
                }
            }
        }
    ]

    result = list(records_col.aggregate(pipeline))
    total_roads = roads_col.count_documents({})

    if not result:
        return {
            "date_range": f"{start.date()} to {end.date()}",
            "total_roads": total_roads,
            "total_records": 0,
            "total_vehicles": 0,
            "avg_speed": 0,
            "min_speed": 0,
            "max_speed": 0,
            "high_congestion_pct": 0,
            "medium_congestion_pct": 0,
            "low_congestion_pct": 0,
            "incident_count": 0,
            "avg_incidents_per_day": 0
        }

    data = result[0]
    total_records = data["total_records"]
    days = max(1, (end.date() - start.date()).days + 1)
    incident_count = int(data.get("incident_count", 0))

    return {
        "date_range": f"{start.date()} to {end.date()}",
        "total_roads": total_roads,
        "total_records": total_records,
        "total_vehicles": int(data["total_vehicles"]),
        "avg_speed": round(data["avg_speed"], 2),
        "min_speed": round(data["min_speed"], 2),
        "max_speed": round(data["max_speed"], 2),
        "high_congestion_pct": round((data["high_congestion_count"] / total_records * 100) if total_records > 0 else 0, 1),
        "medium_congestion_pct": round((data["medium_congestion_count"] / total_records * 100) if total_records > 0 else 0, 1),
        "low_congestion_pct": round((data["low_congestion_count"] / total_records * 100) if total_records > 0 else 0, 1),
        "incident_count": incident_count,
        "avg_incidents_per_day": round(incident_count / days, 2)
    }
