"""
Security Module - Input Validation and Data Sanitization
Provides comprehensive validation and sanitization for all API inputs
"""

import re
from typing import Optional, Any
from pydantic import BaseModel, Field, validator, EmailStr
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


# ============================================
# VALIDATION MODELS
# ============================================

class UserRegisterSchema(BaseModel):
    """Validated user registration data"""
    email: EmailStr = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    
    @validator("password")
    def validate_password_strength(cls, v):
        """Enforce strong password requirements"""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        
        # Check for common weak passwords
        weak_passwords = ["password", "123456", "qwerty", "admin", "letmein"]
        if v.lower() in weak_passwords:
            raise ValueError("Password is too common. Please choose a stronger password")
        
        return v


class UserLoginSchema(BaseModel):
    """Validated user login data"""
    username: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class RoadCreateSchema(BaseModel):
    """Validated road creation data"""
    name: str = Field(..., min_length=1, max_length=255)
    location: str = Field(..., min_length=1, max_length=255)
    road_type: str = Field(..., min_length=1, max_length=50)
    
    @validator("name")
    def validate_name(cls, v):
        """Sanitize road name"""
        if not re.match(r"^[a-zA-Z0-9\s\-.,]+$", v):
            raise ValueError("Road name contains invalid characters")
        return v.strip()
    
    @validator("road_type")
    def validate_road_type(cls, v):
        """Validate road type is from enum"""
        valid_types = ["highway", "urban", "rural", "motorway", "arterial"]
        if v.lower() not in valid_types:
            raise ValueError(f"Road type must be one of: {', '.join(valid_types)}")
        return v.lower()
    
    @validator("location")
    def validate_location(cls, v):
        """Validate location format (latitude, longitude)"""
        try:
            parts = [p.strip() for p in v.split(",")]
            if len(parts) != 2:
                raise ValueError("Location must be in format: latitude, longitude")
            
            lat, lon = float(parts[0]), float(parts[1])
            
            if not (-90 <= lat <= 90):
                raise ValueError("Latitude must be between -90 and 90")
            if not (-180 <= lon <= 180):
                raise ValueError("Longitude must be between -180 and 180")
            
            return v
        except ValueError as e:
            raise ValueError(f"Invalid location format: {str(e)}")


class TrafficRecordSchema(BaseModel):
    """Validated traffic record data"""
    road_id: str = Field(..., min_length=1, max_length=255)
    vehicle_count: int = Field(..., ge=0, le=100000)
    average_speed: float = Field(..., ge=0, le=350)
    
    @validator("road_id")
    def validate_road_id(cls, v):
        """Validate road ID format"""
        if not re.match(r"^[a-f0-9]{24}$", v, re.IGNORECASE):
            raise ValueError("Invalid MongoDB ObjectId format")
        return v
    
    @validator("vehicle_count")
    def validate_vehicle_count(cls, v):
        """Ensure vehicle count is reasonable"""
        if v < 0:
            raise ValueError("Vehicle count cannot be negative")
        if v > 100000:
            raise ValueError("Vehicle count exceeds maximum limit")
        return v
    
    @validator("average_speed")
    def validate_average_speed(cls, v):
        """Validate speed is reasonable"""
        if v < 0:
            raise ValueError("Speed cannot be negative")
        if v > 350:  # Maximum realistic road speed
            raise ValueError("Speed exceeds maximum realistic value")
        return v


class DateRangeSchema(BaseModel):
    """Validated date range for filtering"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    @validator("end_date")
    def validate_date_range(cls, v, values):
        """Ensure end date is after start date"""
        if "start_date" in values and values["start_date"] and v:
            if v <= values["start_date"]:
                raise ValueError("End date must be after start date")
            
            # Prevent querying more than 1 year at a time
            max_range = values["start_date"] + timedelta(days=365)
            if v > max_range:
                raise ValueError("Date range cannot exceed 365 days")
        
        return v


# ============================================
# DATA SANITIZATION
# ============================================

class DataSanitizer:
    """Sanitize API responses to prevent data leaks"""
    
    # Sensitive fields to exclude from responses
    SENSITIVE_FIELDS = {
        "password",
        "password_hash",
        "secret",
        "api_key",
        "private_key",
        "token",
        "refresh_token",
        "access_token"
    }
    
    @staticmethod
    def sanitize_dict(data: dict, depth: int = 5) -> dict:
        """Recursively sanitize dictionary, removing sensitive fields"""
        if depth <= 0:
            return data
        
        sanitized = {}
        
        for key, value in data.items():
            # Skip sensitive fields
            if key.lower() in DataSanitizer.SENSITIVE_FIELDS:
                logger.warning(f"Attempted to expose sensitive field: {key}")
                continue
            
            # Recursively sanitize nested dicts
            if isinstance(value, dict):
                sanitized[key] = DataSanitizer.sanitize_dict(value, depth - 1)
            elif isinstance(value, list):
                sanitized[key] = [
                    DataSanitizer.sanitize_dict(item, depth - 1) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                sanitized[key] = value
        
        return sanitized
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 1000) -> str:
        """Sanitize string to prevent injection attacks"""
        if not isinstance(value, str):
            return str(value)
        
        # Limit string length
        value = value[:max_length]
        
        # Remove null bytes
        value = value.replace("\x00", "")
        
        # Remove control characters
        value = "".join(char for char in value if ord(char) >= 32 or char in "\n\r\t")
        
        return value.strip()


# ============================================
# QUERY INJECTION PREVENTION
# ============================================

class NoSQLInjectionPrevention:
    """Prevent NoSQL injection attacks on MongoDB queries"""
    
    DANGEROUS_OPERATORS = {
        "$ne", "$gt", "$gte", "$lt", "$lte", "$in", "$nin",
        "$and", "$or", "$not", "$nor", "$where", "$exists",
        "$type", "$regex", "$text", "$mod", "$elemMatch"
    }
    
    @staticmethod
    def sanitize_query_object(obj: Any) -> Any:
        """Sanitize query object to prevent injection"""
        if isinstance(obj, dict):
            # Check for dangerous operators
            for key in obj.keys():
                if key.startswith("$") and key in NoSQLInjectionPrevention.DANGEROUS_OPERATORS:
                    # Log suspicious activity
                    logger.warning(f"Suspicious MongoDB operator detected: {key}")
                    # Return sanitized version
                    return None
            
            return {k: NoSQLInjectionPrevention.sanitize_query_object(v) for k, v in obj.items()}
        
        elif isinstance(obj, list):
            return [NoSQLInjectionPrevention.sanitize_query_object(item) for item in obj]
        
        else:
            return obj


# ============================================
# RATE LIMITING HELPERS
# ============================================

class RateLimitConfig:
    """Rate limiting configuration"""
    
    # Requests per minute per IP
    DEFAULT_LIMIT = 60
    
    # Requests per minute for authentication endpoints
    AUTH_LIMIT = 5
    
    # Requests per minute for data export
    EXPORT_LIMIT = 10
    
    # Requests per minute for general API
    API_LIMIT = 100
    
    @staticmethod
    def get_limit_for_endpoint(endpoint: str) -> int:
        """Get rate limit for specific endpoint"""
        if "auth" in endpoint or "login" in endpoint or "register" in endpoint:
            return RateLimitConfig.AUTH_LIMIT
        elif "export" in endpoint or "download" in endpoint:
            return RateLimitConfig.EXPORT_LIMIT
        else:
            return RateLimitConfig.API_LIMIT


# ============================================
# SECURITY HEADERS
# ============================================

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",  # Prevent MIME type sniffing
    "X-Frame-Options": "DENY",  # Prevent clickjacking
    "X-XSS-Protection": "1; mode=block",  # Enable XSS protection
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",  # HSTS
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://unpkg.com; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; img-src 'self' data: https:; font-src 'self' https://fonts.gstatic.com",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=()"
}


if __name__ == "__main__":
    # Test validation
    from pydantic import ValidationError
    
    try:
        user = UserRegisterSchema(
            email="test@example.com",
            password="WeakPass"
        )
    except ValidationError as e:
        print(f"Validation error: {e}")
    
    # Test strong password
    try:
        user = UserRegisterSchema(
            email="test@example.com",
            password="SecurePass123!"
        )
        print(f"✓ User created: {user.email}")
    except ValidationError as e:
        print(f"Validation error: {e}")


# ============================================
# SECURITY HARDENING MIDDLEWARE
# ============================================

from fastapi import Request


async def security_headers_middleware(request: Request, call_next):
    """
    Add security headers to all responses
    Add to main.py middleware stack
    """
    response = await call_next(request)
    
    # Prevent MIME type sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    # Prevent clickjacking attacks
    response.headers["X-Frame-Options"] = "DENY"
    
    # Prevent XSS attacks
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # Enable HSTS (force HTTPS)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    # Remove server header to hide tech stack
    if "server" in response.headers:
        del response.headers["server"]
    
    return response
