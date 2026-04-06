"""JWT token handling and validation."""

import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from config import settings


class JWTHandler:
    """JWT token creation and validation."""
    
    def __init__(self, algorithm: str = settings.JWT_ALGORITHM, 
                 secret_key: str = settings.JWT_SECRET_KEY):
        """
        Initialize JWT handler.
        
        Args:
            algorithm: JWT signing algorithm (default: HS256).
            secret_key: Secret key for token signing.
        """
        if not secret_key or len(secret_key) < 32:
            raise ValueError("JWT secret key must be at least 32 characters")
        
        self.algorithm = algorithm
        self.secret_key = secret_key
    
    def create_token(self, subject: str, expires_delta: Optional[timedelta] = None,
                    additional_claims: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a JWT token.
        
        Args:
            subject: Token subject (usually user ID or username).
            expires_delta: Token expiration time (default: from config).
            additional_claims: Additional claims to include in token.
        
        Returns:
            Encoded JWT token.
        """
        if not subject:
            raise ValueError("Token subject cannot be empty")
        
        if expires_delta is None:
            expires_delta = settings.jwt_expire_delta
        
        now = datetime.now(timezone.utc)
        expire = now + expires_delta
        
        payload = {
            "sub": str(subject),
            "iat": now,
            "exp": expire,
            "type": "access"
        }
        
        if additional_claims:
            payload.update(additional_claims)
        
        # Create token
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def create_refresh_token(self, subject: str) -> str:
        """
        Create a refresh token.
        
        Args:
            subject: Token subject (usually user ID).
        
        Returns:
            Encoded refresh token.
        """
        return self.create_token(
            subject,
            expires_delta=settings.jwt_refresh_expire_delta,
            additional_claims={"type": "refresh"}
        )
    
    def verify_token(self, token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: Token to verify.
            token_type: Expected token type ("access" or "refresh").
        
        Returns:
            Decoded token payload if valid, None otherwise.
        """
        if not token:
            return None
        
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            
            # Verify token type
            if payload.get("type") != token_type:
                return None
            
            return payload
        
        except jwt.ExpiredSignatureError:
            # Token has expired
            return None
        except jwt.InvalidTokenError:
            # Invalid token
            return None
        except Exception:
            # Any other error
            return None
    
    def get_token_claims(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Get claims from token without verification (use carefully).
        Useful for debugging and logging.
        
        Args:
            token: JWT token.
        
        Returns:
            Decoded claims or None if invalid.
        """
        try:
            return jwt.decode(token, options={"verify_signature": False})
        except Exception:
            return None
    
    def is_token_expired(self, token: str) -> bool:
        """
        Check if token is expired.
        
        Args:
            token: JWT token.
        
        Returns:
            True if token is expired, False otherwise.
        """
        payload = self.get_token_claims(token)
        if not payload or "exp" not in payload:
            return True
        
        try:
            exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
            return datetime.now(timezone.utc) >= exp_time
        except (ValueError, TypeError):
            return True


# Global JWT handler instance
jwt_handler = JWTHandler()
