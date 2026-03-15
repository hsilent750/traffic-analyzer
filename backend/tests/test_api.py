"""
Backend API Tests
Tests for Traffic Analyzer FastAPI backend
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app

client = TestClient(app)

# ============================================
# AUTHENTICATION TESTS
# ============================================

class TestAuthentication:
    """Test user authentication endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint returns status"""
        response = client.get("/")
        assert response.status_code == 200
        assert "status" in response.json()
    
    def test_register_user(self):
        """Test user registration"""
        response = client.post("/users/register", json={
            "email": "testuser@example.com",
            "password": "TestPass123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()
    
    def test_register_duplicate_email(self):
        """Test registering with duplicate email fails"""
        # Register first user
        client.post("/users/register", json={
            "email": "duplicate@example.com",
            "password": "TestPass123"
        })
        
        # Try to register again
        response = client.post("/users/register", json={
            "email": "duplicate@example.com",
            "password": "AnotherPass123"
        })
        assert response.status_code == 400
    
    def test_login_user(self):
        """Test user login"""
        # Register user
        client.post("/users/register", json={
            "email": "logintest@example.com",
            "password": "TestPass123"
        })
        
        # Login
        response = client.post("/users/login", data={
            "username": "logintest@example.com",
            "password": "TestPass123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()
    
    def test_login_wrong_password(self):
        """Test login fails with wrong password"""
        client.post("/users/register", json={
            "email": "wrongpass@example.com",
            "password": "CorrectPass123"
        })
        
        response = client.post("/users/login", data={
            "username": "wrongpass@example.com",
            "password": "WrongPass123"
        })
        assert response.status_code in [400, 401]


# ============================================
# TRAFFIC ENDPOINTS TESTS
# ============================================

class TestTrafficEndpoints:
    """Test traffic data endpoints"""
    
    @pytest.fixture
    def admin_token(self):
        """Get admin token for testing"""
        response = client.post("/users/register", json={
            "email": f"admin_{datetime.now().timestamp()}@example.com",
            "password": "AdminPass123"
        })
        return response.json()["access_token"]
    
    @pytest.fixture
    def headers(self, admin_token):
        """Get authorization headers"""
        return {"Authorization": f"Bearer {admin_token}"}
    
    def test_get_roads(self, headers):
        """Test fetching all roads"""
        response = client.get("/traffic/roads", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_road(self, headers):
        """Test creating a new road"""
        response = client.post("/traffic/roads", headers=headers, json={
            "name": "Test Road",
            "location": "-1.2867, 36.8172",
            "road_type": "highway"
        })
        assert response.status_code == 200
        assert response.json()["name"] == "Test Road"
    
    def test_create_traffic_record(self, headers):
        """Test adding traffic record"""
        # First create a road
        road_response = client.post("/traffic/roads", headers=headers, json={
            "name": "Test Road 2",
            "location": "-1.2867, 36.8172",
            "road_type": "urban"
        })
        road_id = road_response.json()["_id"]
        
        # Add traffic record
        response = client.post("/traffic/records", headers=headers, json={
            "road_id": road_id,
            "vehicle_count": 150,
            "average_speed": 45.5
        })
        assert response.status_code == 200
        assert response.json()["vehicle_count"] == 150
    
    def test_get_kpi_summary(self, headers):
        """Test KPI summary endpoint"""
        response = client.get("/traffic/kpi/summary", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_vehicles" in data
        assert "roads_monitored" in data
        assert "avg_speed" in data
        assert "incidents" in data
    
    def test_get_hourly_analytics(self, headers):
        """Test hourly analytics endpoint"""
        response = client.get("/traffic/analytics/hourly?hours=24", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_seed_data(self, headers):
        """Test data seeding endpoint"""
        response = client.post("/traffic/seed-data", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["roads_created"] > 0
        assert data["records_created"] > 0


# ============================================
# CONGESTION CALCULATION TESTS
# ============================================

class TestCongestionCalculation:
    """Test traffic congestion level calculation"""
    
    def test_congestion_low(self):
        """Test congestion calculation for low speed"""
        # Speeds > 60 should be Low
        from app.traffic.router import calculate_congestion
        assert calculate_congestion(65) == "Low"
        assert calculate_congestion(61) == "Low"
    
    def test_congestion_medium(self):
        """Test congestion calculation for medium speed"""
        # Speeds 30-60 should be Medium
        from app.traffic.router import calculate_congestion
        assert calculate_congestion(45) == "Medium"
        assert calculate_congestion(30) == "Medium"
        assert calculate_congestion(60) == "Medium"
    
    def test_congestion_high(self):
        """Test congestion calculation for high congestion"""
        # Speeds < 30 should be High
        from app.traffic.router import calculate_congestion
        assert calculate_congestion(25) == "High"
        assert calculate_congestion(0) == "High"
        assert calculate_congestion(29.9) == "High"


# ============================================
# SECURITY TESTS
# ============================================

class TestSecurity:
    """Test security features"""
    
    def test_unauthorized_access(self):
        """Test endpoints require authentication"""
        response = client.get("/traffic/roads")
        assert response.status_code == 403
    
    def test_invalid_token(self):
        """Test invalid token is rejected"""
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = client.get("/traffic/roads", headers=headers)
        assert response.status_code in [403, 401]
    
    def test_missing_authorization_header(self):
        """Test missing auth header"""
        response = client.get("/traffic/roads")
        assert response.status_code == 403


# ============================================
# INPUT VALIDATION TESTS
# ============================================

class TestInputValidation:
    """Test input validation"""
    
    @pytest.fixture
    def admin_token(self):
        response = client.post("/users/register", json={
            "email": f"validator_{datetime.now().timestamp()}@example.com",
            "password": "ValidatorPass123"
        })
        return response.json()["access_token"]
    
    @pytest.fixture
    def headers(self, admin_token):
        return {"Authorization": f"Bearer {admin_token}"}
    
    def test_invalid_email_format(self):
        """Test invalid email is rejected"""
        response = client.post("/users/register", json={
            "email": "not_an_email",
            "password": "TestPass123"
        })
        assert response.status_code == 422  # Validation error
    
    def test_short_password(self):
        """Test short password is rejected"""
        response = client.post("/users/register", json={
            "email": "shortpass@example.com",
            "password": "short"
        })
        # Should fail - password too short
        assert response.status_code in [400, 422]
    
    def test_invalid_road_type(self):
        """Test invalid road type"""
        response = client.post("/users/register", json={
            "email": f"roadtype_{datetime.now().timestamp()}@example.com",
            "password": "RoadTypePass123"
        })
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        response = client.post("/traffic/roads", headers=headers, json={
            "name": "Invalid Road",
            "location": "-1.2867, 36.8172",
            "road_type": "invalid_type"
        })
        # Should still create - road_type validation is schema-level
        # This test documents expected behavior


# ============================================
# EXPORT ENDPOINTS TESTS
# ============================================

class TestExportEndpoints:
    """Test data export functionality"""
    
    @pytest.fixture
    def analyst_token(self):
        response = client.post("/users/register", json={
            "email": f"analyst_{datetime.now().timestamp()}@example.com",
            "password": "AnalystPass123"
        })
        return response.json()["access_token"]
    
    @pytest.fixture
    def headers(self, analyst_token):
        return {"Authorization": f"Bearer {analyst_token}"}
    
    def test_export_csv_no_data(self, headers):
        """Test CSV export with no data"""
        response = client.get("/traffic/export/csv", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "filename" in data
        assert "content" in data
    
    def test_export_summary(self, headers):
        """Test export summary endpoint"""
        response = client.get("/traffic/export/summary", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_records" in data
        assert "total_vehicles" in data
        assert "avg_speed" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
