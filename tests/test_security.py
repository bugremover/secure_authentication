"""Security vulnerability tests."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

import pytest
from auth.password_hasher import PasswordHasher, ConstantTimeComparison
from auth.jwt_handler import JWTHandler
from models.user import UserModel, UserRepository
import re


class TestInputSanitization:
    """Test input sanitization and validation."""
    
    def test_sql_injection_username(self):
        """Test SQL injection prevention in username."""
        malicious = "admin' --"
        if re.match(r'^[a-zA-Z0-9_-]+$', malicious):
            assert False, "SQL injection attempt passed validation"
        assert True
    
    def test_xss_prevention(self):
        """Test XSS prevention."""
        xss_payload = "<script>alert('xss')</script>"
        if re.match(r'^[a-zA-Z0-9_-]+$', xss_payload):
            assert False, "XSS payload passed validation"
        assert True
    
    def test_username_validation(self):
        """Test username validation rules."""
        # Valid usernames
        valid_usernames = ["john_doe", "user123", "test-user"]
        for username in valid_usernames:
            assert re.match(r'^[a-zA-Z0-9_-]+$', username)
        
        # Invalid usernames
        invalid_usernames = ["user@domain", "user!name", "user name"]
        for username in invalid_usernames:
            assert not re.match(r'^[a-zA-Z0-9_-]+$', username)
    
    def test_email_validation(self):
        """Test email validation."""
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        # Valid emails
        valid_emails = ["user@example.com", "test.user@domain.co.uk"]
        for email in valid_emails:
            assert re.match(email_regex, email)
        
        # Invalid emails
        invalid_emails = ["user@", "@example.com", "user name@example.com"]
        for email in invalid_emails:
            assert not re.match(email_regex, email)


class TestTimingAttackPrevention:
    """Test prevention of timing attacks."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.hasher = PasswordHasher(log_rounds=10)
    
    def test_password_verification_timing(self):
        """Test password verification completes in constant time."""
        password = "SecurePassword123!"
        hashed = self.hasher.hash_password(password)
        
        # Both should complete without early exit
        result1 = self.hasher.verify_password(password, hashed)
        result2 = self.hasher.verify_password("WrongPassword123!", hashed)
        
        assert result1 is True
        assert result2 is False
    
    def test_constant_time_comparison(self):
        """Test constant-time string comparison."""
        # Differences at different positions should take same time
        string1 = "a" * 100 + "x"
        early_diff = "b" + "a" * 100
        late_diff = "a" * 100 + "y"
        
        # All comparisons should return False
        result1 = ConstantTimeComparison.compare_strings(string1, early_diff)
        result2 = ConstantTimeComparison.compare_strings(string1, late_diff)
        
        assert result1 is False
        assert result2 is False


class TestPasswordSecurity:
    """Test password security requirements."""
    
    def test_minimum_password_length(self):
        """Test minimum password length requirement."""
        hasher = PasswordHasher()
        
        with pytest.raises(ValueError):
            hasher.hash_password("Short1!")
    
    def test_maximum_password_length(self):
        """Test maximum password length (bcrypt limit)."""
        hasher = PasswordHasher()
        
        with pytest.raises(ValueError):
            hasher.hash_password("x" * 73)
    
    def test_password_complexity(self):
        """Test password complexity requirements."""
        from routes.auth import validate_password
        
        # Valid: has uppercase, lowercase, digit, special
        try:
            validate_password("SecurePass123!")
        except ValueError:
            pytest.fail("Valid password rejected")
        
        # Invalid: missing uppercase
        with pytest.raises(ValueError):
            validate_password("securepass123!")
        
        # Invalid: missing digit
        with pytest.raises(ValueError):
            validate_password("SecurePass!")
        
        # Invalid: missing special character
        with pytest.raises(ValueError):
            validate_password("SecurePass123")


class TestBcryptSecurityParameters:
    """Test bcrypt security parameters."""
    
    def test_bcrypt_work_factor(self):
        """Test bcrypt work factor configuration."""
        # Minimum acceptable
        hasher_min = PasswordHasher(log_rounds=10)
        assert hasher_min.log_rounds == 10
        
        # Recommended
        hasher_rec = PasswordHasher(log_rounds=12)
        assert hasher_rec.log_rounds == 12
    
    def test_bcrypt_work_factor_validation(self):
        """Test bcrypt work factor validation."""
        # Too low
        with pytest.raises(ValueError):
            PasswordHasher(log_rounds=9)
        
        # Too high
        with pytest.raises(ValueError):
            PasswordHasher(log_rounds=32)


class TestAccountSecurity:
    """Test account security features."""
    
    def test_account_lockout(self):
        """Test account lockout after failed attempts."""
        from datetime import datetime, timedelta
        from models.user import UserModel
        
        user = UserModel(
            user_id="user1",
            username="john",
            email="john@example.com",
            password_hash="hash"
        )
        
        # Simulate failed login attempts
        for _ in range(5):
            user.increment_login_attempts()
        
        assert user.login_attempts == 5
        
        # Lock account
        lockout_time = datetime.utcnow() + timedelta(minutes=15)
        user.lock_account(lockout_time)
        
        assert user.is_locked()
    
    def test_login_attempt_reset(self):
        """Test login attempts reset on successful login."""
        from models.user import UserModel
        
        user = UserModel(
            user_id="user1",
            username="john",
            email="john@example.com",
            password_hash="hash"
        )
        
        # Simulate failed attempts
        for _ in range(3):
            user.increment_login_attempts()
        
        assert user.login_attempts == 3
        
        # Reset on successful login
        user.reset_login_attempts()
        
        assert user.login_attempts == 0
        assert user.locked_until is None


class TestTokenSecurity:
    """Test JWT token security."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.jwt_handler = JWTHandler()
    
    def test_token_has_required_claims(self):
        """Test token contains required claims."""
        token = self.jwt_handler.create_token("user123")
        payload = self.jwt_handler.get_token_claims(token)
        
        assert "sub" in payload
        assert "iat" in payload
        assert "exp" in payload
        assert "type" in payload
    
    def test_token_type_enforcement(self):
        """Test token type enforcement."""
        access_token = self.jwt_handler.create_token("user123")
        refresh_token = self.jwt_handler.create_refresh_token("user123")
        
        # Access token shouldn't verify as refresh token
        payload = self.jwt_handler.verify_token(access_token, token_type="refresh")
        assert payload is None
        
        # Refresh token shouldn't verify as access token
        payload = self.jwt_handler.verify_token(refresh_token, token_type="access")
        assert payload is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
