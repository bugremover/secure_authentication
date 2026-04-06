"""Authentication and JWT tests."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

import pytest
from auth.jwt_handler import JWTHandler
from auth.password_hasher import PasswordHasher, ConstantTimeComparison
from datetime import timedelta


class TestPasswordHasher:
    """Test password hashing security."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.hasher = PasswordHasher(log_rounds=10)  # Use 10 for faster tests
    
    def test_password_hashing(self):
        """Test basic password hashing."""
        password = "SecurePassword123!"
        hash1 = self.hasher.hash_password(password)
        
        # Different calls should produce different hashes
        hash2 = self.hasher.hash_password(password)
        assert hash1 != hash2
    
    def test_password_verification(self):
        """Test password verification."""
        password = "SecurePassword123!"
        hashed = self.hasher.hash_password(password)
        
        assert self.hasher.verify_password(password, hashed)
        assert not self.hasher.verify_password("WrongPassword123!", hashed)
    
    def test_password_length_validation(self):
        """Test password length validation."""
        with pytest.raises(ValueError):
            self.hasher.hash_password("short")
        
        with pytest.raises(ValueError):
            self.hasher.hash_password("x" * 73)
    
    def test_timing_attack_resistance(self):
        """Test resistance to timing attacks."""
        password = "SecurePassword123!"
        hashed = self.hasher.hash_password(password)
        
        # Both should complete in reasonable time
        # (Hard to test exact timing without specialized tools)
        should_fail = "WrongPassword123!"
        assert not self.hasher.verify_password(should_fail, hashed)


class TestConstantTimeComparison:
    """Test constant-time comparison functions."""
    
    def test_string_comparison_equal(self):
        """Test equal strings."""
        assert ConstantTimeComparison.compare_strings("hello", "hello")
    
    def test_string_comparison_different(self):
        """Test different strings."""
        assert not ConstantTimeComparison.compare_strings("hello", "world")
    
    def test_string_comparison_length_different(self):
        """Test strings of different lengths."""
        assert not ConstantTimeComparison.compare_strings("hello", "hello!")
    
    def test_bytes_comparison_equal(self):
        """Test equal byte strings."""
        assert ConstantTimeComparison.compare_bytes(b"hello", b"hello")
    
    def test_bytes_comparison_different(self):
        """Test different byte strings."""
        assert not ConstantTimeComparison.compare_bytes(b"hello", b"world")
    
    def test_bytes_comparison_early_difference(self):
        """Test bytes different at start."""
        assert not ConstantTimeComparison.compare_bytes(b"hello", b"xello")
    
    def test_bytes_comparison_late_difference(self):
        """Test bytes different at end."""
        assert not ConstantTimeComparison.compare_bytes(b"hello", b"hellx")


class TestJWTHandler:
    """Test JWT token handling."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.jwt_handler = JWTHandler()
    
    def test_token_creation(self):
        """Test basic token creation."""
        token = self.jwt_handler.create_token("user123")
        assert token
        assert isinstance(token, str)
        assert token.count('.') == 2  # JWT has 3 parts
    
    def test_token_verification(self):
        """Test token verification."""
        user_id = "user123"
        token = self.jwt_handler.create_token(user_id)
        
        payload = self.jwt_handler.verify_token(token)
        assert payload is not None
        assert payload["sub"] == user_id
        assert payload["type"] == "access"
    
    def test_token_expiration(self):
        """Test token expiration."""
        # Create token that expires immediately
        token = self.jwt_handler.create_token(
            "user123",
            expires_delta=timedelta(seconds=-1)
        )
        
        payload = self.jwt_handler.verify_token(token)
        assert payload is None
    
    def test_refresh_token(self):
        """Test refresh token creation and verification."""
        user_id = "user123"
        token = self.jwt_handler.create_refresh_token(user_id)
        
        payload = self.jwt_handler.verify_token(token, token_type="refresh")
        assert payload is not None
        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"
    
    def test_token_invalid_signature(self):
        """Test token with invalid signature."""
        token = self.jwt_handler.create_token("user123")
        # Modify token
        modified_token = token[:-5] + "xxxxx"
        
        payload = self.jwt_handler.verify_token(modified_token)
        assert payload is None
    
    def test_token_claims_extraction(self):
        """Test extracting claims without verification."""
        token = self.jwt_handler.create_token("user123")
        claims = self.jwt_handler.get_token_claims(token)
        
        assert claims is not None
        assert claims["sub"] == "user123"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
