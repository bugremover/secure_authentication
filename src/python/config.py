"""Configuration management for the authentication system."""

import os
from datetime import timedelta
from typing import Optional

class Settings:
    """Application settings."""
    
    # API Configuration
    API_TITLE = "Secure Authentication API"
    API_VERSION = "1.0.0"
    
    # JWT Configuration
    JWT_ALGORITHM = "HS256"
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "TvO2QWgL1EP7FLUaixNBBOja7zk1Cp6rDefns4r0jRn")
    JWT_EXPIRE_MINUTES = 15
    JWT_REFRESH_EXPIRE_DAYS = 7
    
    # Bcrypt Configuration
    BCRYPT_LOG_ROUNDS = 12

    
    # Server Configuration
    HOST = "0.0.0.0"
    PORT = 8000
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # Database Configuration
    # Supports both PostgreSQL and SQLite
    # PostgreSQL: postgresql://user:password@localhost:5432/auth_db
    # SQLite: sqlite:///./auth.db
    POSTGRES_USER = os.getenv("POSTGRES_USER", "authuser")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secure_password_123")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "auth_db")
    
    # Build DATABASE_URL - prioritize explicit DATABASE_URL, fallback to individual vars
    if os.getenv("DATABASE_URL"):
        DATABASE_URL = os.getenv("DATABASE_URL")
    elif os.getenv("USE_POSTGRESQL", "False").lower() == "true":
        DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    else:
        DATABASE_URL = "sqlite:///./auth.db"
    
    # Security Headers
    CORS_ORIGINS = ["*"]
    
    # Session Configuration
    SESSION_TIMEOUT_MINUTES = 30
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15
    
    @property
    def jwt_expire_delta(self) -> timedelta:
        """Return JWT token expiration delta."""
        return timedelta(minutes=self.JWT_EXPIRE_MINUTES)
    
    @property
    def jwt_refresh_expire_delta(self) -> timedelta:
        """Return JWT refresh token expiration delta."""
        return timedelta(days=self.JWT_REFRESH_EXPIRE_DAYS)


settings = Settings()
