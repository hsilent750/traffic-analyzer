"""
Predictive Analytics & Machine Learning
Forecasts traffic patterns and congestion
"""

from fastapi import APIRouter, Depends
from app.database.mongo import get_db
from app.auth.roles import require_role
from datetime import datetime, timedelta
from bson import ObjectId
import numpy as np
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/traffic/forecast", tags=["Predictions"])


def simple_linear_regression(x: np.ndarray, y: np.ndarray):
    """
    Simple linear regression implementation
    Returns coefficients (slope, intercept)
    """
    n = len(x)
    mean_x = np.mean(x)
    mean_y = np.mean(y)
    
    numerator = np.sum((x - mean_x) * (y - mean_y))
    denominator = np.sum((x - mean_x) ** 2)
    
    slope = numerator / denominator if denominator != 0 else 0
    intercept = mean_y - slope * mean_x
    
    return slope, intercept


def predict_value(x: float, slope: float, intercept: float) -> float:
    """Simple linear prediction"""
    return slope * x + intercept


def calculate_congestion_score(vehicle_count: int, avg_speed: float) -> str:
    """
    Calculate congestion level based on metrics
    vehicle_count: number of vehicles
    avg_speed: average speed (km/h)
    """
    if avg_speed < 10 or vehicle_count > 500:
        return "High"
    elif avg_speed < 30 or vehicle_count > 300:
        return "Medium"
    else:
        return "Low"


@router.get("/roads/{road_id}/vehicle-count")
async def forecast_vehicle_count(
    road_id: str,
    days_ahead: int = 7,
    user=Depends(require_role(["admin", "analyst"]))
):
    """
    Forecast vehicle count for next N days
    Uses historical data with linear regression
    """
    try:
        db = get_db()
        
        # Get last 30 days of data
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        records = list(db.traffic_records.find(
            {
                "road_id": ObjectId(road_id),
                "timestamp": {"$gte": thirty_days_ago}
            },
            sort=[("timestamp", 1)],
            limit=100
        ))
        
        if len(records) < 5:
            return {
                "error": "Insufficient data for forecast",
                "records_available": len(records),
                "minimum_required": 5
            }
        
        # Prepare data for regression
        x_data = np.arange(len(records))
        y_data = np.array([r.get("vehicle_count", 0) for r in records])
        
        # Train model
        slope, intercept = simple_linear_regression(x_data, y_data)
        
        # Generate forecast
        forecast_points = []
        latest_index = len(records)
        
        for day in range(1, days_ahead + 1):
            predicted_vehicles = predict_value(
                latest_index + day,
                slope,
                intercept
            )
            # Ensure non-negative
            predicted_vehicles = max(0, int(predicted_vehicles))
            
            forecast_date = datetime.utcnow() + timedelta(days=day)
            forecast_points.append({
                "date": forecast_date.isoformat(),
                "predicted_vehicle_count": predicted_vehicles,
                "confidence": "medium"
            })
        
        return {
            "road_id": road_id,
            "forecast_days": days_ahead,
            "model": "linear_regression",
            "historical_data_points": len(records),
            "trend": "increasing" if slope > 0 else "decreasing",
            "trend_strength": abs(slope),
            "forecast": forecast_points,
            "generated_at": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Forecast error: {str(e)}")
        return {"error": str(e)}


@router.get("/roads/{road_id}/congestion")
async def forecast_congestion(
    road_id: str,
    days_ahead: int = 7,
    user=Depends(require_role(["admin", "analyst"]))
):
    """
    Forecast congestion patterns for next N days
    """
    try:
        db = get_db()
        
        # Get historical data
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        records = list(db.traffic_records.find(
            {
                "road_id": ObjectId(road_id),
                "timestamp": {"$gte": thirty_days_ago}
            },
            sort=[("timestamp", -1)],
            limit=100
        ))
        
        # Group by hour of day to find patterns
        hourly_patterns = {}
        for record in records:
            hour = record["timestamp"].hour
            if hour not in hourly_patterns:
                hourly_patterns[hour] = []
            hourly_patterns[hour].append({
                "vehicles": record.get("vehicle_count", 0),
                "speed": record.get("average_speed", 0)
            })
        
        # Generate forecast based on patterns
        forecast_points = []
        for day in range(1, days_ahead + 1):
            forecast_date = datetime.utcnow() + timedelta(days=day)
            hour = forecast_date.hour
            
            if hour in hourly_patterns:
                avg_vehicles = np.mean([p["vehicles"] for p in hourly_patterns[hour]])
                avg_speed = np.mean([p["speed"] for p in hourly_patterns[hour]])
            else:
                avg_vehicles = np.mean([p["vehicles"] for record in records for p in record.values()])
                avg_speed = 40
            
            congestion = calculate_congestion_score(int(avg_vehicles), avg_speed)
            
            forecast_points.append({
                "date": forecast_date.isoformat(),
                "hour": hour,
                "predicted_congestion": congestion,
                "predicted_vehicles": int(avg_vehicles),
                "predicted_speed": float(avg_speed)
            })
        
        return {
            "road_id": road_id,
            "forecast_days": days_ahead,
            "model": "pattern_analysis",
            "forecast": forecast_points,
            "patterns_found": len(hourly_patterns),
            "generated_at": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Congestion forecast error: {str(e)}")
        return {"error": str(e)}
