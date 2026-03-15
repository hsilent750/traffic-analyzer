from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class RoadCreate(BaseModel):
    name: str
    location: str
    road_type: str  # highway / urban / rural

class RoadOut(BaseModel):
    id: str = Field(alias="_id")
    name: str
    location: str
    road_type: str

    class Config:
        populate_by_name = True


class IncidentCreate(BaseModel):
    latitude: float
    longitude: float
    incident_type: str
    description: Optional[str] = None


class IncidentOut(BaseModel):
    id: str = Field(alias="_id")
    latitude: float
    longitude: float
    incident_type: str
    description: Optional[str] = None
    reporter: Optional[str] = None
    timestamp: datetime

    class Config:
        populate_by_name = True

class TrafficRecordCreate(BaseModel):
    road_id: str
    vehicle_count: int
    average_speed: float
    incident_type: Optional[str] = None  # "accident" | "police_check" | null (congestion only)

class TrafficRecordOut(BaseModel):
    id: str = Field(alias="_id")
    road_id: str
    vehicle_count: int
    average_speed: float
    congestion_level: str
    incident_type: Optional[str] = None
    timestamp: datetime

    class Config:
        populate_by_name = True