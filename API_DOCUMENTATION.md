# Traffic Analyzer - Complete API Documentation

## Table of Contents
1. [Authentication](#authentication)
2. [Traffic Endpoints](#traffic-endpoints)
3. [User Endpoints](#user-endpoints)
4. [Analytics Endpoints](#analytics-endpoints)
5. [WebSocket](#websocket)
6. [Error Handling](#error-handling)
7. [Rate Limiting](#rate-limiting)

---

## Base URL

**Development:** `http://localhost:8000`
**Production:** `https://api.traffic-analyzer.example.com`

---

## Authentication

All protected endpoints require JWT token in Authorization header:

```bash
Authorization: Bearer <jwt_token>
```

### Register User
**POST** `/api/users/register`

```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (201):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Validation:**
- Email: Valid email format
- Password: Min 8 chars, 1 uppercase, 1 lowercase, 1 digit, 1 special char

---

### Login User
**POST** `/api/users/login`

```bash
curl -X POST http://localhost:8000/api/users/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePass123!"
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

## Traffic Endpoints

### Get All Roads
**GET** `/api/traffic/roads`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
[
  {
    "_id": "65a1b2c3d4e5f6g7h8i9j0k1",
    "name": "Nairobi Highway",
    "location": "-1.2867, 36.8172",
    "road_type": "highway",
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

**Rate Limit:** 60 requests/minute

---

### Create Road
**POST** `/api/traffic/roads`

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Body:**
```json
{
  "name": "Main Street",
  "location": "-1.28, 36.81",
  "road_type": "urban"
}
```

**Validation:**
- name: 1-255 chars, alphanumeric + spaces/punctuation
- location: "latitude, longitude" format (-90 to 90, -180 to 180)
- road_type: highway|urban|rural|motorway|arterial

**Response (200):**
```json
{
  "_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "name": "Main Street",
  "location": "-1.28, 36.81",
  "road_type": "urban"
}
```

---

### Add Traffic Record
**POST** `/api/traffic/records`

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Body:**
```json
{
  "road_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "vehicle_count": 150,
  "average_speed": 45.5
}
```

**Validation:**
- road_id: Valid MongoDB ObjectId
- vehicle_count: 0-100,000
- average_speed: 0-350 km/h

**Response (200):**
```json
{
  "_id": "65a1c2c3d4e5f6g7h8i9j0k2",
  "road_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "vehicle_count": 150,
  "average_speed": 45.5,
  "timestamp": "2024-01-15T10:35:00Z",
  "congestion": "Medium"
}
```

**Rate Limit:** 60 requests/minute

---

## Analytics Endpoints

### Get KPI Summary
**GET** `/api/traffic/kpi/summary`

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "total_vehicles": 23085,
  "roads_monitored": 6,
  "avg_speed": 48.53,
  "incidents": 42,
  "high_congestion_roads": 2,
  "update_timestamp": "2024-01-15T10:35:00Z"
}
```

**Rate Limit:** 60 requests/minute

---

### Get Hourly Analytics
**GET** `/api/traffic/analytics/hourly?hours=24`

**Query Parameters:**
- `hours`: Number of hours to fetch (default: 24, max: 168)

**Response (200):**
```json
[
  {
    "hour": 0,
    "vehicle_count": 250,
    "avg_speed": 45.5,
    "incidents": 2
  },
  {
    "hour": 1,
    "vehicle_count": 180,
    "avg_speed": 52.3,
    "incidents": 1
  }
]
```

**Rate Limit:** 60 requests/minute

---

### Export Data as CSV
**GET** `/api/traffic/export/csv?start_date=2024-01-01&end_date=2024-01-15`

**Query Parameters (Optional):**
- `start_date`: ISO 8601 format (YYYY-MM-DD)
- `end_date`: ISO 8601 format (YYYY-MM-DD)

**Response (200):**
```json
{
  "filename": "traffic_export_2024-01-15.csv",
  "content": "timestamp,road_name,vehicle_count,avg_speed,congestion\n2024-01-15 10:00,Main St,150,45.5,Medium\n..."
}
```

**Rate Limit:** 10 requests/minute

---

### Get Export Summary
**GET** `/api/traffic/export/summary?start_date=2024-01-01&end_date=2024-01-15`

**Response (200):**
```json
{
  "total_records": 5000,
  "total_vehicles": 23085,
  "avg_speed": 48.53,
  "min_speed": 15,
  "max_speed": 85,
  "high_congestion_pct": 35.2,
  "medium_congestion_pct": 45,
  "low_congestion_pct": 19.8,
  "period": "2024-01-01 to 2024-01-15"
}
```

**Rate Limit:** 10 requests/minute

---

## WebSocket

### Real-time Traffic Updates

**URL:** `ws://localhost:8000/ws/traffic?token=<jwt_token>`

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/traffic?token=' + token);

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Traffic update:', data);
};
```

**Message Format:**
```json
{
  "type": "traffic_update",
  "data": {
    "total_vehicles": 23085,
    "avg_speed": 48.53,
    "timestamp": "2024-01-15T10:35:00Z"
  }
}
```

**Rate Limit:** 1 message per second

---

## Error Handling

The API returns standard HTTP status codes. A JSON body will contain a `detail` field describing the error. Common responses include:

| Code | Meaning | Typical Cause |
|------|---------|---------------|
| 200  | OK | Successful request |
| 201  | Created | Resource created (e.g. user registration) |
| 400  | Bad Request | Validation failure or malformed input |
| 401  | Unauthorized | Missing/invalid JWT token |
| 403  | Forbidden | Insufficient role/permissions |
| 404  | Not Found | Resource does not exist |
| 429  | Too Many Requests | Rate limit exceeded; see `Retry-After` header |
| 500  | Internal Server Error | Unexpected server error |


### Error Response Format

**400 - Bad Request (Validation Error):**
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "invalid email format",
      "type": "value_error.email"
    }
  ]
}
```

**401 - Unauthorized:**
```json
{
  "detail": "Not authenticated"
}
```

**403 - Forbidden:**
```json
{
  "detail": "Not enough permissions"
}
```

**404 - Not Found:**
```json
{
  "detail": "Resource not found"
}
```

**429 - Too Many Requests:**
```json
{
  "detail": "Rate limit exceeded. Please try again later.",
  "retry_after": 60
}
```

**500 - Internal Server Error:**
```json
{
  "detail": "Internal server error"
}
```

---

## WebSocket

Traffic Analyzer supports a real-time WebSocket channel for updates. Connect to:

```
wss://<base_url>/ws/traffic
```

After connecting with a valid JWT (send as `Authorization` header), the server will push JSON
messages when roads or traffic records change. Example payloads:

```json
{ "type": "traffic_updated", "timestamp": "2025-02-28T12:00:00" }
{ "type": "roads_updated", "timestamp": "2025-02-28T12:00:00" }
```

Clients should handle reconnection logic and filter messages by type if desired.

## Rate Limiting

### Limits by Endpoint Type

| Endpoint Type | Limit | Window |
|---------------|-------|--------|
| Authentication | 5 requests | 1 minute |
| Export | 10 requests | 1 minute |
| General API | 60 requests | 1 minute |

### Rate Limit Headers

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 59
X-RateLimit-Reset: 1708790460
Retry-After: 60
```

---

## Try It Out

### Using cURL

```bash
# Register user
curl -X POST http://localhost:8000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123!"}'

# Get roads (requires token from register response)
curl -X GET http://localhost:8000/api/traffic/roads \
  -H "Authorization: Bearer <token>"

# Create road
curl -X POST http://localhost:8000/api/traffic/roads \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Main St","location":"-1.28,36.81","road_type":"urban"}'

# Get KPI summary
curl -X GET http://localhost:8000/api/traffic/kpi/summary \
  -H "Authorization: Bearer <token>"

# Export data
curl -X GET "http://localhost:8000/api/traffic/export/csv?start_date=2024-01-01&end_date=2024-01-15" \
  -H "Authorization: Bearer <token>" \
  -o traffic_export.csv
```

### Using Python

```python
import requests
import json

BASE_URL = "http://localhost:8000/api"

# Register
response = requests.post(f"{BASE_URL}/users/register", json={
    "email": "test@example.com",
    "password": "SecurePass123!"
})
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Get roads
response = requests.get(f"{BASE_URL}/traffic/roads", headers=headers)
roads = response.json()

# Create road
response = requests.post(f"{BASE_URL}/traffic/roads", 
    headers=headers,
    json={
        "name": "Main Street",
        "location": "-1.28, 36.81",
        "road_type": "urban"
    }
)
road = response.json()

# Get summary
response = requests.get(f"{BASE_URL}/traffic/kpi/summary", headers=headers)
summary = response.json()

print(f"Total vehicles: {summary['total_vehicles']}")
print(f"Average speed: {summary['avg_speed']} km/h")
```

### Using JavaScript/Fetch

```javascript
const baseUrl = "http://localhost:8000/api";

// Register
const registerResponse = await fetch(`${baseUrl}/users/register`, {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({
    email: "test@example.com",
    password: "SecurePass123!"
  })
});
const { access_token } = await registerResponse.json();
const headers = {"Authorization": `Bearer ${access_token}`};

// Get roads
const roadsResponse = await fetch(`${baseUrl}/traffic/roads`, {
  headers
});
const roads = await roadsResponse.json();

// Create road
const createResponse = await fetch(`${baseUrl}/traffic/roads`, {
  method: "POST",
  headers: {
    ...headers,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    name: "Main Street",
    location: "-1.28, 36.81",
    road_type: "urban"
  })
});
const newRoad = await createResponse.json();

// Get summary
const summaryResponse = await fetch(`${baseUrl}/traffic/kpi/summary`, {
  headers
});
const summary = await summaryResponse.json();

console.log(`Total vehicles: ${summary.total_vehicles}`);
```

---

## API Documentation UI

- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:** http://localhost:8000/api/redoc
- **OpenAPI Schema:** http://localhost:8000/api/openapi.json

---

## Support & Issues

For API issues, refer to:
1. [SECURITY_HARDENING.md](SECURITY_HARDENING.md) - Security features
2. [TEST_GUIDE.md](TEST_GUIDE.md) - Testing
3. [USER_GUIDE.md](USER_GUIDE.md) - User documentation

---

**API Version:** 1.0.0
**Last Updated:** February 24, 2026
**Status:** ✅ Production Ready
