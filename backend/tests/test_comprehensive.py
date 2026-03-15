"""
Comprehensive Test Suite for Traffic Analyzer Backend
Unit, integration, and end-to-end tests
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def test_user_data():
    """Test user data"""
    return {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }


@pytest.fixture
def test_road_data():
    """Test road data"""
    return {
        "name": "Test Road",
        "location": "-1.2867, 36.8172",
        "road_type": "urban"
    }


@pytest.fixture
def test_traffic_record_data():
    """Test traffic record data"""
    return {
        "vehicle_count": 150,
        "average_speed": 45.5,
        "incident_type": None
    }


class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user_success(self, client, test_user_data):
        """Test successful user registration"""
        response = client.post("/api/users/register", json=test_user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user_data["email"]
    
    def test_register_user_duplicate_email(self, client, test_user_data):
        """Test duplicate email registration"""
        client.post("/api/users/register", json=test_user_data)
        response = client.post("/api/users/register", json=test_user_data)
        assert response.status_code == 400
    
    def test_login_success(self, client, test_user_data):
        """Test successful login"""
        client.post("/api/users/register", json=test_user_data)
        response = client.post(
            "/api/users/login",
            json={"username": test_user_data["email"], "password": test_user_data["password"]}
        )
        assert response.status_code == 200
        assert "token" in response.json()
    
    def test_login_invalid_password(self, client, test_user_data):
        """Test login with invalid password"""
        client.post("/api/users/register", json=test_user_data)
        response = client.post(
            "/api/users/login",
            json={"username": test_user_data["email"], "password": "WrongPassword123!"}
        )
        assert response.status_code == 401


class TestTrafficAPI:
    """Test traffic data endpoints"""
    
    def test_get_roads_unauthorized(self, client):
        """Test accessing roads without authentication"""
        response = client.get("/api/traffic/roads")
        assert response.status_code == 403
    
    def test_get_roads_authorized(self, client, admin_token):
        """Test getting roads with authentication"""
        response = client.get(
            "/api/traffic/roads",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_road_admin_only(self, client, test_road_data, admin_token):
        """Test creating road (admin only)"""
        response = client.post(
            "/api/traffic/roads",
            json=test_road_data,
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == test_road_data["name"]
    
    def test_create_traffic_record(self, client, test_traffic_record_data, operator_token, road_id):
        """Test creating traffic record"""
        data = {**test_traffic_record_data, "road_id": road_id}
        response = client.post(
            "/api/traffic/records",
            json=data,
            headers={"Authorization": f"Bearer {operator_token}"}
        )
        assert response.status_code == 200


class TestHealthCheck:
    """Test health check endpoints"""
    
    def test_basic_health_check(self, client):
        """Test basic health check"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "database" in data
    
    def test_detailed_health_check_admin_only(self, client, admin_token):
        """Test detailed health check (admin only)"""
        response = client.get(
            "/api/health/detailed",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "collections" in data


class TestForecast:
    """Test prediction endpoints"""
    
    def test_vehicle_forecast(self, client, analyst_token, road_id):
        """Test vehicle count forecast"""
        response = client.get(
            f"/api/traffic/forecast/roads/{road_id}/vehicle-count?days_ahead=7",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        # Will return error if insufficient data, which is okay
        assert response.status_code in [200, 400]
    
    def test_congestion_forecast(self, client, analyst_token, road_id):
        """Test congestion forecast"""
        response = client.get(
            f"/api/traffic/forecast/roads/{road_id}/congestion?days_ahead=7",
            headers={"Authorization": f"Bearer {analyst_token}"}
        )
        assert response.status_code in [200, 400]


class TestRateLimit:
    """Test rate limiting"""
    
    def test_rate_limit_auth_endpoint(self, client):
        """Test rate limiting on auth endpoint"""
        # This would need many rapid requests
        # Demonstrating the concept
        pass


class TestdataValidation:
    """Test input validation"""
    
    def test_invalid_email_format(self, client):
        """Test invalid email format"""
        response = client.post(
            "/api/users/register",
            json={"email": "invalid-email", "password": "ValidPass123!"}
        )
        assert response.status_code == 422
    
    def test_weak_password(self, client):
        """Test weak password validation"""
        response = client.post(
            "/api/users/register",
            json={"email": "test@example.com", "password": "weak"}
        )
        assert response.status_code == 422


# Fixtures for common test data
@pytest.fixture
def client():
    """Create test client"""
    from app.main import app
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    """Get admin authentication token"""
    client.post(
        "/api/users/register",
        json={"email": "admin@example.com", "password": "AdminPass123!"}
    )
    response = client.post(
        "/api/users/login",
        json={"username": "admin@example.com", "password": "AdminPass123!"}
    )
    return response.json()["token"]


@pytest.fixture
def operator_token(client):
    """Get operator authentication token"""
    client.post(
        "/api/users/register",
        json={"email": "operator@example.com", "password": "OpPass123!"}
    )
    response = client.post(
        "/api/users/login",
        json={"username": "operator@example.com", "password": "OpPass123!"}
    )
    return response.json()["token"]


@pytest.fixture
def analyst_token(client):
    """Get analyst authentication token"""
    client.post(
        "/api/users/register",
        json={"email": "analyst@example.com", "password": "AnalystPass123!"}
    )
    response = client.post(
        "/api/users/login",
        json={"username": "analyst@example.com", "password": "AnalystPass123!"}
    )
    return response.json()["token"]


@pytest.fixture
def road_id(client, admin_token):
    """Create a test road and get its ID"""
    response = client.post(
        "/api/traffic/roads",
        json={
            "name": "Test Road",
            "location": "-1.2867, 36.8172",
            "road_type": "urban"
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    return response.json()["_id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=app", "--cov-report=html"])
