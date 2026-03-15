"""
OpenAPI Schema Enhancement for Traffic Analyzer
Provides comprehensive endpoint documentation with examples
Import this to enhance Swagger/ReDoc documentation
"""

# Request and Response Examples for OpenAPI Documentation

OPENAPI_EXAMPLES = {
    "user_register": {
        "description": "User registration with email and password",
        "value": {
            "email": "admin@example.com",
            "password": "Admin@123456"
        }
    },
    "user_login": {
        "description": "User login credentials",
        "value": {
            "username": "admin@example.com",
            "password": "Admin@123456"
        }
    },
    "traffic_record": {
        "description": "Traffic record with vehicle count, speed, and incident type",
        "value": {
            "road_id": "road_1",
            "vehicle_count": 150,
            "average_speed": 45.5,
            "incident_type": "none"
        }
    },
    "traffic_record_update": {
        "description": "Update traffic record fields",
        "value": {
            "vehicle_count": 175,
            "average_speed": 44.2,
            "incident_type": "police_check"
        }
    },
    "road_create": {
        "description": "Create new road for monitoring",
        "value": {
            "name": "Mombasa Road",
            "location": "-1.2867, 36.8172",
            "road_type": "highway"
        }
    },
    "road_update": {
        "description": "Update road information",
        "value": {
            "name": "Mombasa Road Extended",
            "road_type": "urban"
        }
    },
    "health_check_response": {
        "description": "Health check response indicating system status",
        "value": {
            "status": "healthy",
            "timestamp": "2026-02-28T11:30:00Z",
            "database": "connected"
        }
    },
    "health_check_detailed": {
        "description": "Detailed health check with database statistics",
        "value": {
            "status": "healthy",
            "timestamp": "2026-02-28T11:30:00Z",
            "database": "connected",
            "collections": {
                "users": 25,
                "roads": 12,
                "traffic_records": 2450
            },
            "database_size_mb": 45.2,
            "uptime_seconds": 86400
        }
    },
    "traffic_records_list": {
        "description": "List of traffic records with timestamps",
        "value": [
            {
                "_id": "507f1f77bcf86cd799439011",
                "road_id": "road_1",
                "vehicle_count": 150,
                "average_speed": 45.5,
                "congestion_level": 35,
                "incident_type": "none",
                "timestamp": "2026-02-28T10:30:00Z"
            },
            {
                "_id": "507f1f77bcf86cd799439012",
                "road_id": "road_1",
                "vehicle_count": 165,
                "average_speed": 42.3,
                "congestion_level": 42,
                "incident_type": "accident",
                "timestamp": "2026-02-28T10:35:00Z"
            }
        ]
    },
    "roads_list": {
        "description": "List of monitored roads",
        "value": [
            {
                "_id": "road_1",
                "name": "Mombasa Road",
                "location": "-1.2867, 36.8172",
                "road_type": "highway",
                "created_at": "2026-01-01T00:00:00Z"
            },
            {
                "_id": "road_2",
                "name": "Thika Road",
                "location": "-1.2500, 36.8500",
                "road_type": "urban",
                "created_at": "2026-01-01T00:00:00Z"
            }
        ]
    },
    "congestion_data": {
        "description": "Hourly congestion statistics",
        "value": [
            {
                "timestamp": "2026-02-28T09:00:00",
                "congestion_level": 25,
                "vehicle_count": 100,
                "average_speed": 55.2,
                "record_count": 5
            },
            {
                "timestamp": "2026-02-28T10:00:00",
                "congestion_level": 45,
                "vehicle_count": 180,
                "average_speed": 42.5,
                "record_count": 8
            }
        ]
    },
    "peak_hours_analysis": {
        "description": "Peak hour analysis over specified period",
        "value": {
            "peak_hour": "08:00",
            "hourly_distribution": [
                {
                    "hour": "00:00",
                    "congestion": 12,
                    "vehicle_count": 45,
                    "record_count": 2
                },
                {
                    "hour": "08:00",
                    "congestion": 82,
                    "vehicle_count": 420,
                    "record_count": 15
                },
                {
                    "hour": "17:00",
                    "congestion": 78,
                    "vehicle_count": 390,
                    "record_count": 14
                }
            ],
            "analysis_period_days": 7
        }
    },
    "forecast_response": {
        "description": "7-day vehicle count forecast",
        "value": [
            {
                "date": "2026-03-01",
                "predicted_vehicles": 158,
                "confidence": 0.85,
                "trend": "increasing"
            },
            {
                "date": "2026-03-02",
                "predicted_vehicles": 165,
                "confidence": 0.84,
                "trend": "increasing"
            },
            {
                "date": "2026-03-03",
                "predicted_vehicles": 172,
                "confidence": 0.83,
                "trend": "increasing"
            }
        ]
    },
    "error_unauthorized": {
        "description": "Unauthorized - missing or invalid token",
        "value": {
            "detail": "Not authenticated"
        }
    },
    "error_forbidden": {
        "description": "Forbidden - insufficient privileges",
        "value": {
            "detail": "Not authorized to perform this action"
        }
    },
    "error_not_found": {
        "description": "Resource not found",
        "value": {
            "detail": "Record not found"
        }
    },
    "error_validation": {
        "description": "Validation error",
        "value": {
            "detail": [
                {
                    "loc": ["body", "vehicle_count"],
                    "msg": "ensure this value is greater than 0",
                    "type": "value_error.number.not_gt"
                }
            ]
        }
    },
    "error_rate_limit": {
        "description": "Rate limit exceeded",
        "value": {
            "detail": "Rate limit exceeded. Retry after 30 seconds."
        }
    },
    "token_response": {
        "description": "JWT token response after login",
        "value": {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiaWF0IjoxNjQ1OTY0MDAwLCJleHAiOjE2NDU5NjQwMDAsInJvbGUiOiJhZG1pbiJ9.signature",
            "token_type": "bearer",
            "expires_in": 86400
        }
    },
    "user_response": {
        "description": "User profile information",
        "value": {
            "_id": "507f1f77bcf86cd799439011",
            "email": "user@example.com",
            "role": "analyst",
            "created_at": "2026-01-15T08:00:00Z"
        }
    },
    "road_statistics": {
        "description": "Comprehensive road statistics",
        "value": [
            {
                "_id": "road_1",
                "name": "Mombasa Road",
                "location": "-1.2867, 36.8172",
                "road_type": "highway",
                "avg_speed": 48.5,
                "avg_congestion": 32.1,
                "max_vehicles": 520,
                "min_vehicles": 45,
                "incidents": 3,
                "total_records": 240
            }
        ]
    },
    "incident_analysis": {
        "description": "Incident pattern analysis",
        "value": {
            "analysis_period_days": 7,
            "incidents_by_type": [
                {
                    "type": "accident",
                    "count": 5,
                    "roads_affected": 3
                },
                {
                    "type": "police_check",
                    "count": 3,
                    "roads_affected": 2
                }
            ],
            "top_incident_roads": [
                {
                    "road_id": "road_1",
                    "road_name": "Mombasa Road",
                    "incident_count": 4,
                    "incident_types": ["accident", "police_check"]
                }
            ],
            "total_incidents": 8
        }
    },
    "congestion_heatmap": {
        "description": "Congestion heatmap data (hours × days)",
        "value": {
            "hours": ["00:00", "01:00", "02:00", "03:00", "04:00", "05:00", "06:00", "07:00", "08:00"],
            "days": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "data": [
                [12, 10, 8, 5, 4, 3, 8, 25, 82],
                [15, 12, 10, 8, 6, 5, 12, 35, 85],
                [18, 14, 12, 10, 8, 7, 15, 40, 88],
                [20, 16, 14, 12, 10, 9, 18, 42, 90],
                [22, 18, 16, 14, 12, 11, 20, 45, 92],
                [25, 20, 18, 16, 14, 13, 22, 48, 95],
                [20, 15, 13, 10, 8, 6, 16, 38, 85]
            ],
            "analysis_period_days": 30
        }
    },
    "performance_summary": {
        "description": "Network performance summary",
        "value": {
            "status": "Moderate Congestion",
            "status_emoji": "⚠️",
            "avg_congestion": 45.2,
            "avg_speed": 44.8,
            "total_vehicles": 1850,
            "roads_monitored": 12,
            "timestamp": "2026-02-28T11:30:00Z"
        }
    }
}


# API Tags Documentation
API_TAGS_METADATA = [
    {
        "name": "Authentication",
        "description": "User registration, login, and profile management"
    },
    {
        "name": "Traffic",
        "description": "Traffic record management - Create, read, update, delete traffic data"
    },
    {
        "name": "Roads",
        "description": "Road management - Create, read, update, delete monitored roads"
    },
    {
        "name": "Analytics",
        "description": "Traffic analytics and aggregated statistics for analysis and visualization"
    },
    {
        "name": "Forecast",
        "description": "Predictive analytics - Vehicle count and congestion forecasting"
    },
    {
        "name": "Health",
        "description": "System health monitoring and status endpoints"
    },
    {
        "name": "WebSocket",
        "description": "Real-time traffic updates via WebSocket connection"
    }
]


# Role-Based Access Control Documentation
RBAC_DOCUMENTATION = {
    "public": {
        "description": "Public access (no authentication required)",
        "permissions": [
            "GET /api/health",
        ]
    },
    "analyst": {
        "description": "Analytics and reporting access",
        "permissions": [
            "GET /api/traffic/records",
            "GET /api/traffic/roads",
            "GET /api/traffic/analytics/*",
            "GET /api/traffic/forecast/*",
            "GET /api/users/me"
        ]
    },
    "operator": {
        "description": "Data entry and basic operations",
        "permissions": [
            "GET /api/traffic/records",
            "POST /api/traffic/records",
            "PUT /api/traffic/records/{id}",
            "DELETE /api/traffic/records/{id}",
            "GET /api/traffic/roads",
            "GET /api/users/me"
        ]
    },
    "admin": {
        "description": "Full system access including user and configuration management",
        "permissions": [
            "GET /api/traffic/*",
            "POST /api/traffic/*",
            "PUT /api/traffic/*",
            "DELETE /api/traffic/*",
            "GET /api/users/*",
            "POST /api/users/*",
            "PUT /api/users/*",
            "DELETE /api/users/*",
            "GET /api/health/detailed"
        ]
    }
}


# Security Documentation
SECURITY_DOCUMENTATION = {
    "authentication": {
        "type": "http",
        "scheme": "bearer",
        "bearer_format": "JWT",
        "description": "JWT token obtained via /api/users/login"
    },
    "rate_limiting": {
        "general": "100 requests per minute per IP",
        "login": "30 requests per minute per IP",
        "register": "10 requests per hour per IP",
        "headers": [
            "X-RateLimit-Limit: Total requests allowed",
            "X-RateLimit-Remaining: Requests remaining",
            "X-RateLimit-Reset: Time when counter resets (Unix timestamp)"
        ]
    },
    "headers": [
        {
            "name": "X-Content-Type-Options",
            "value": "nosniff",
            "description": "Prevent MIME type sniffing"
        },
        {
            "name": "X-Frame-Options",
            "value": "DENY",
            "description": "Prevent clickjacking"
        },
        {
            "name": "X-XSS-Protection",
            "value": "1; mode=block",
            "description": "Enable XSS protection"
        },
        {
            "name": "Strict-Transport-Security",
            "value": "max-age=31536000",
            "description": "Enforce HTTPS connections"
        }
    ]
}


# HTTP Status Codes Documentation
HTTP_STATUS_CODES = {
    "200": {
        "description": "OK - Request successful",
        "examples": ["GET successful", "POST successful", "PUT successful"]
    },
    "201": {
        "description": "Created - Resource created successfully",
        "examples": ["POST /api/users/register", "POST /api/traffic/records"]
    },
    "400": {
        "description": "Bad Request - Invalid input or parameters",
        "examples": ["Invalid email format", "Missing required field", "Invalid data type"]
    },
    "401": {
        "description": "Unauthorized - Missing or invalid authentication",
        "examples": ["Missing token", "Expired token", "Invalid credentials"]
    },
    "403": {
        "description": "Forbidden - Insufficient privileges",
        "examples": ["Admin action attempted by non-admin", "User trying to delete another user's data"]
    },
    "404": {
        "description": "Not Found - Resource doesn't exist",
        "examples": ["Record not found", "Road not found", "User not found"]
    },
    "422": {
        "description": "Unprocessable Entity - Validation error",
        "examples": ["Invalid data format", "Constraint violation", "Type mismatch"]
    },
    "429": {
        "description": "Too Many Requests - Rate limit exceeded",
        "examples": ["Too many login attempts", "API quota exceeded"]
    },
    "500": {
        "description": "Internal Server Error - Server error",
        "examples": ["Database connection failed", "Unexpected error"]
    }
}


# API Usage Examples by Language
USAGE_EXAMPLES = {
    "python": """
import requests

# Login and get token
response = requests.post(
    'http://localhost:8000/api/users/login',
    data={'username': 'user@example.com', 'password': 'Password123!'}
)
token = response.json()['access_token']

# Create traffic record
headers = {'Authorization': f'Bearer {token}'}
data = {
    'road_id': 'road_1',
    'vehicle_count': 150,
    'average_speed': 45.5,
    'incident_type': 'none'
}
response = requests.post(
    'http://localhost:8000/api/traffic/records',
    json=data,
    headers=headers
)
print(response.json())

# Get records
response = requests.get(
    'http://localhost:8000/api/traffic/records',
    headers=headers
)
records = response.json()
print(f"Found {len(records)} records")
""",
    "javascript": """
// Login
const loginRes = await fetch('http://localhost:8000/api/users/login', {
  method: 'POST',
  body: new URLSearchParams({
    username: 'user@example.com',
    password: 'Password123!'
  })
});
const { access_token } = await loginRes.json();
const headers = { Authorization: `Bearer ${access_token}` };

// Create record
const createRes = await fetch('http://localhost:8000/api/traffic/records', {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    road_id: 'road_1',
    vehicle_count: 150,
    average_speed: 45.5,
    incident_type: 'none'
  })
});
const record = await createRes.json();
console.log('Created:', record);

// Get records
const getRes = await fetch('http://localhost:8000/api/traffic/records', {
  headers
});
const records = await getRes.json();
console.log(`Found ${records.length} records`);
""",
    "curl": """
# Register user
curl -X POST http://localhost:8000/api/users/register \\
  -H "Content-Type: application/json" \\
  -d '{"email": "user@example.com", "password": "Password123!"}'

# Login
export TOKEN=$(curl -X POST http://localhost:8000/api/users/login \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d 'username=user@example.com&password=Password123!' | jq -r '.access_token')

# Create traffic record
curl -X POST http://localhost:8000/api/traffic/records \\
  -H "Authorization: Bearer $TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "road_id": "road_1",
    "vehicle_count": 150,
    "average_speed": 45.5,
    "incident_type": "none"
  }'

# Get records
curl -X GET http://localhost:8000/api/traffic/records \\
  -H "Authorization: Bearer $TOKEN"
"""
}


if __name__ == "__main__":
    print("OpenAPI Schema Enhancements Loaded")
    print(f"- {len(OPENAPI_EXAMPLES)} example schemas")
    print(f"- {len(API_TAGS_METADATA)} API tag groups")
    print(f"- {len(RBAC_DOCUMENTATION)} RBAC roles")
    print(f"- {len(USAGE_EXAMPLES)} language examples")
