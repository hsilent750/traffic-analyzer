"""
pytest configuration for backend tests
"""

import pytest
from httpx import AsyncClient
from app.main import app


@pytest.fixture
def client():
    """Provide TestClient for API testing"""
    from fastapi.testclient import TestClient
    return TestClient(app)


@pytest.fixture
async def async_client():
    """Provide AsyncClient for async API testing"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_db():
    """Mock database for testing"""
    return {
        "users": [],
        "roads": [],
        "traffic_records": []
    }


@pytest.fixture
def sample_user():
    """Sample user data for tests"""
    return {
        "email": "test@example.com",
        "password": "TestPassword123",
        "role": "analyst"
    }


@pytest.fixture
def sample_road():
    """Sample road data for tests"""
    return {
        "name": "Test Road",
        "location": "-1.2867, 36.8172",
        "road_type": "highway"
    }


@pytest.fixture
def sample_traffic_record():
    """Sample traffic record for tests"""
    return {
        "road_id": "test_road_123",
        "vehicle_count": 150,
        "average_speed": 45.5,
        "timestamp": "2024-01-01T10:00:00"
    }


# Test markers
def pytest_configure(config):
    """Register custom markers"""
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
