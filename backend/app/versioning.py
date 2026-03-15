"""
API Versioning Handler
Manages v1 and v2 API versions for backwards compatibility
"""

from fastapi import APIRouter, APIVersion
from typing import Optional

# Example of how to structure versioned APIs


class APIVersionManager:
    """Manages API versions"""
    
    def __init__(self):
        self.v1_router = APIRouter(prefix="/api/v1")
        self.v2_router = APIRouter(prefix="/api/v2")
    
    def get_version_info(self):
        """Get API version information"""
        return {
            "api_versions": ["v1", "v2"],
            "current_version": "v1",
            "latest_version": "v2",
            "v1": {
                "status": "stable",
                "release_date": "2025-06-01",
                "features": [
                    "Traffic data CRUD",
                    "User management",
                    "KPI dashboard",
                    "Real-time WebSocket updates"
                ]
            },
            "v2": {
                "status": "active",
                "release_date": "2026-01-15",
                "new_features": [
                    "Traffic forecasting",
                    "Advanced analytics",
                    "Performance metrics",
                    "Enhanced security"
                ],
                "breaking_changes": []
            }
        }


# API Version Migration Guide
MIGRATION_GUIDE = """
# Migrating from API v1 to v2

## Changes in v2:

### 1. Forecast Endpoints (NEW)
- GET /api/v2/traffic/forecast/roads/{road_id}/vehicle-count
- GET /api/v2/traffic/forecast/roads/{road_id}/congestion

### 2. Enhanced Health Check (NEW)
- GET /api/v2/health (basic)
- GET /api/v2/health/detailed (admin-only with database stats)

### 3. Monitoring Endpoints (NEW)
- GET /api/v2/metrics (application metrics)

### 4. Backwards Compatible Changes
- All v1 endpoints remain unchanged
- New fields are optional in v2 responses
- Clients should use versioned URLs for stability

## Example Migration:

```python
# Old v1 endpoint
GET /api/traffic/roads

# New v2 endpoint (with same functionality)
GET /api/v2/traffic/roads

# Use v1 if stability is critical
# Use v2 for new features like forecasting
```

## Deprecation Schedule:
- v1 will be supported until 2027-01-15
- v2 is the recommended version for new projects
"""
