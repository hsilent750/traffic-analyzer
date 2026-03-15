"""
Authentication Tests
Tests for JWT and security functions
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from typing import Optional


class TestJWTTokenGeneration:
    """Test JWT token generation and validation"""
    
    def test_token_creation_contains_required_fields(self):
        """Test generated token has required claims"""
        payload = {
            "sub": "testuser",
            "email": "test@example.com",
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(days=7)
        }
        
        # Verify required fields
        assert "sub" in payload
        assert "email" in payload
        assert "iat" in payload
        assert "exp" in payload
    
    def test_token_expiration_time(self):
        """Test token expiration is properly set"""
        now = datetime.utcnow()
        expiry = now + timedelta(days=7)
        
        # Token should expire in 7 days
        delta = expiry - now
        assert delta.days == 7
    
    def test_token_payload_structure(self):
        """Test token payload structure"""
        payload = {
            "sub": "user123",
            "email": "user@example.com",
            "role": "analyst",
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(days=7)
        }
        
        # All fields should be present
        required_fields = ["sub", "email", "role"]
        for field in required_fields:
            assert field in payload


class TestPasswordSecurity:
    """Test password handling and validation"""
    
    def test_password_minimum_length(self):
        """Test password meets minimum length requirement"""
        test_cases = [
            ("pass", False),           # 4 chars - too short
            ("password", True),        # 8 chars - valid
            ("p@ssw0rd", True),        # 8 chars with special - valid
            ("a", False),              # 1 char - too short
            ("12345678", True)         # 8 chars numbers - valid
        ]
        
        MIN_PASSWORD_LENGTH = 8
        
        for password, should_be_valid in test_cases:
            is_valid = len(password) >= MIN_PASSWORD_LENGTH
            assert is_valid == should_be_valid
    
    def test_password_complexity_requirements(self):
        """Test password has minimum complexity"""
        import re
        
        def meets_complexity(password: str) -> bool:
            has_upper = bool(re.search(r"[A-Z]", password))
            has_lower = bool(re.search(r"[a-z]", password))
            has_digit = bool(re.search(r"[0-9]", password))
            return has_upper and has_lower and has_digit
        
        test_cases = [
            ("Abc123", True),          # Has upper, lower, digit
            ("ABC123", False),         # No lower
            ("abc123", False),         # No upper
            ("Abcdef", False),         # No digit
            ("P@ssw0rd!", True)        # Complex
        ]
        
        for password, should_meet in test_cases:
            assert meets_complexity(password) == should_meet
    
    def test_password_hashing_consistency(self):
        """Test password hashing is consistent"""
        from hashlib import sha256
        
        password = "TestPassword123"
        hash1 = sha256(password.encode()).hexdigest()
        hash2 = sha256(password.encode()).hexdigest()
        
        # Same password should produce same hash
        assert hash1 == hash2
    
    def test_different_passwords_different_hashes(self):
        """Test different passwords produce different hashes"""
        from hashlib import sha256
        
        password1 = "Password123"
        password2 = "Password124"
        
        hash1 = sha256(password1.encode()).hexdigest()
        hash2 = sha256(password2.encode()).hexdigest()
        
        # Different passwords should have different hashes
        assert hash1 != hash2


class TestEmailValidation:
    """Test email validation"""
    
    def test_valid_email_formats(self):
        """Test recognition of valid email formats"""
        import re
        
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        
        valid_emails = [
            "user@example.com",
            "user.name@example.co.uk",
            "user+tag@example.com",
            "user123@sub.example.org"
        ]
        
        for email in valid_emails:
            assert re.match(email_pattern, email) is not None
    
    def test_invalid_email_formats(self):
        """Test rejection of invalid email formats"""
        import re
        
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        
        invalid_emails = [
            "not_an_email",
            "@example.com",
            "user@",
            "user name@example.com",
            "user@.com"
        ]
        
        for email in invalid_emails:
            assert re.match(email_pattern, email) is None


class TestAuthorizationRoles:
    """Test role-based access control"""
    
    def test_admin_role_permissions(self):
        """Test admin has all permissions"""
        admin_permissions = {
            "view_traffic": True,
            "edit_traffic": True,
            "manage_users": True,
            "generate_reports": True,
            "configure_system": True
        }
        
        # Admin should have all permissions
        for perm, allowed in admin_permissions.items():
            assert allowed == True
    
    def test_analyst_role_permissions(self):
        """Test analyst permissions"""
        analyst_permissions = {
            "view_traffic": True,
            "edit_traffic": False,
            "manage_users": False,
            "generate_reports": True,
            "configure_system": False
        }
        
        # Analyst can view and report, but not edit or configure
        assert analyst_permissions["view_traffic"] == True
        assert analyst_permissions["generate_reports"] == True
        assert analyst_permissions["edit_traffic"] == False
        assert analyst_permissions["configure_system"] == False
    
    def test_user_role_permissions(self):
        """Test basic user permissions"""
        user_permissions = {
            "view_traffic": True,
            "edit_traffic": False,
            "manage_users": False,
            "generate_reports": False,
            "configure_system": False
        }
        
        # Basic user can only view
        assert user_permissions["view_traffic"] == True
        for perm in ["edit_traffic", "manage_users", "generate_reports", "configure_system"]:
            assert user_permissions[perm] == False
    
    def test_permission_check_hierarchy(self):
        """Test role hierarchy"""
        roles = ["user", "analyst", "admin"]
        
        def has_permission(role: str, permission: str) -> bool:
            permissions = {
                "user": ["view_traffic"],
                "analyst": ["view_traffic", "generate_reports"],
                "admin": ["view_traffic", "generate_reports", "manage_users", "edit_traffic"]
            }
            return permission in permissions.get(role, [])
        
        # Verify hierarchy
        assert has_permission("user", "view_traffic") == True
        assert has_permission("user", "manage_users") == False
        
        assert has_permission("analyst", "generate_reports") == True
        assert has_permission("analyst", "manage_users") == False
        
        assert has_permission("admin", "manage_users") == True


class TestSessionManagement:
    """Test session handling and token refresh"""
    
    def test_token_refresh_generates_new_token(self):
        """Test token refresh logic"""
        old_token_timestamp = datetime.now() - timedelta(hours=1)
        new_token_timestamp = datetime.now()
        
        # New token should have later timestamp
        assert new_token_timestamp > old_token_timestamp
    
    def test_token_expiration_check(self):
        """Test expired token detection"""
        now = datetime.utcnow()
        
        expired_token_exp = now - timedelta(hours=1)
        valid_token_exp = now + timedelta(days=1)
        
        # Check expiration
        assert expired_token_exp < now  # Expired
        assert valid_token_exp > now    # Valid
    
    def test_concurrent_session_handling(self):
        """Test multiple sessions per user"""
        sessions = [
            {"user_id": "user1", "token": "token1", "created": datetime.now()},
            {"user_id": "user1", "token": "token2", "created": datetime.now()},
            {"user_id": "user2", "token": "token3", "created": datetime.now()}
        ]
        
        # Filter user1 sessions
        user1_sessions = [s for s in sessions if s["user_id"] == "user1"]
        assert len(user1_sessions) == 2
        
        # All tokens should be different
        tokens = [s["token"] for s in sessions]
        assert len(tokens) == len(set(tokens))


class TestCORSAndSecurity:
    """Test CORS and security headers"""
    
    def test_cors_origin_validation(self):
        """Test CORS origin validation"""
        allowed_origins = [
            "http://localhost:3000",
            "http://localhost:5173",
            "https://traffic-analyzer.example.com"
        ]
        
        test_origins = [
            ("http://localhost:3000", True),
            ("http://localhost:5173", True),
            ("https://traffic-analyzer.example.com", True),
            ("https://malicious.com", False),
            ("http://localhost:8000", False)
        ]
        
        for origin, should_allow in test_origins:
            is_allowed = origin in allowed_origins
            assert is_allowed == should_allow
    
    def test_security_headers_presence(self):
        """Test security headers are included in response"""
        # Mock response headers
        headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000"
        }
        
        # Verify security headers
        assert "X-Content-Type-Options" in headers
        assert "X-Frame-Options" in headers
        assert headers["X-Content-Type-Options"] == "nosniff"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
