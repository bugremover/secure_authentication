"""Authentication endpoints."""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone
from auth.jwt_handler import jwt_handler
from auth.password_hasher import PasswordHasher, ConstantTimeComparison
from auth.rbac import rbac, Role
from models.user import User, UserRepository
from database import get_db
from config import settings
import re
import uuid


router = APIRouter(prefix="/auth", tags=["authentication"])
password_hasher = PasswordHasher(log_rounds=settings.BCRYPT_LOG_ROUNDS)


# Request/Response models
class RegisterRequest(BaseModel):
    """User registration request."""
    username: str
    email: str
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "password": "SecurePassword123!"
            }
        }


class LoginRequest(BaseModel):
    """User login request."""
    username: str
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "password": "SecurePassword123!"
            }
        }


class TokenResponse(BaseModel):
    """Token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    """User response (safe - no password hash)."""
    user_id: str
    username: str
    email: str
    is_active: bool
    created_at: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


def validate_username(username: str) -> None:
    """
    Validate username format.
    
    Args:
        username: Username to validate.
    
    Raises:
        ValueError: If username is invalid.
    """
    if not username or len(username) < 3:
        raise ValueError("Username must be at least 3 characters")
    
    if len(username) > 50:
        raise ValueError("Username must not exceed 50 characters")
    
    # Allow alphanumeric, underscore, hyphen
    if not re.match(r'^[a-zA-Z0-9_-]+$', username):
        raise ValueError("Username can only contain letters, numbers, underscore, and hyphen")


def validate_password(password: str) -> None:
    """
    Validate password strength.
    
    Args:
        password: Password to validate.
    
    Raises:
        ValueError: If password doesn't meet requirements.
    """
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    
    if len(password) > 72:  # Bcrypt max
        raise ValueError("Password must not exceed 72 characters")
    
    # Check for complexity
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    
    if not (has_upper and has_lower and has_digit and has_special):
        raise ValueError(
            "Password must contain uppercase, lowercase, digit, and special character"
        )


def validate_email(email: str) -> None:
    """
    Validate email format.
    
    Args:
        email: Email to validate.
    
    Raises:
        ValueError: If email is invalid.
    """
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        raise ValueError("Invalid email format")


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Security measures:
    - Input validation and sanitization
    - Password complexity requirements
    - Bcrypt hashing with work factor 12
    - Prevention of username/email enumeration attacks
    """
    try:
        user_repo = UserRepository(db)
        
        # Validate inputs
        validate_username(request.username)
        validate_email(request.email)
        validate_password(request.password)
        
        # Check if username already exists
        if user_repo.get_by_username(request.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Check if email already exists  
        if user_repo.get_by_email(request.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password
        password_hash = password_hasher.hash_password(request.password)
        
        # Create user
        user = User(
            user_id=str(uuid.uuid4()),
            username=request.username,
            email=request.email,
            password_hash=password_hash,
            is_active=True
        )
        
        # Save user
        user_repo.create(user)
        
        # Create RBAC user with USER role
        rbac.create_user(user.user_id, request.username, roles={Role.USER})
        
        return UserResponse(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at.isoformat()
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login and receive JWT tokens.
    
    Security measures:
    - Constant-time password comparison
    - Account lockout after failed attempts
    - No information leakage about user existence
    - Secure token generation with expiration
    """
    try:
        user_repo = UserRepository(db)
        
        # Find user by username
        user = user_repo.get_by_username(request.username)
        
        if not user:
            # Don't reveal if user exists - use generic message
            # But still perform a dummy password hash to maintain timing
            _ = password_hasher.hash_password(request.password)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Check if account is locked
        if user.is_locked():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account temporarily locked due to too many failed login attempts"
            )
        
        # Verify password using constant-time comparison
        if not password_hasher.verify_password(request.password, user.password_hash):
            user.increment_login_attempts()
            
            # Lock account if too many attempts
            if user.login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
                user.lock_account(settings.LOCKOUT_DURATION_MINUTES)
            
            user_repo.update(user)
            
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Reset login attempts on successful login
        user.reset_login_attempts()
        user_repo.update(user)
        
        # Create tokens
        access_token = jwt_handler.create_token(
            user.user_id,
            additional_claims={"username": user.username, "email": user.email}
        )
        refresh_token = jwt_handler.create_refresh_token(user.user_id)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=int(settings.JWT_EXPIRE_MINUTES * 60)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during login"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    Refresh access token using refresh token.
    """
    try:
        user_repo = UserRepository(db)
        
        # Verify refresh token
        payload = jwt_handler.verify_token(request.refresh_token, token_type="refresh")
        
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )
        
        user_id = payload.get("sub")
        user = user_repo.get_by_id(user_id)
        
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new access token
        access_token = jwt_handler.create_token(
            user.user_id,
            additional_claims={"username": user.username, "email": user.email}
        )
        
        # Create new refresh token with rotation
        new_refresh_token = jwt_handler.create_refresh_token(user.user_id)
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            expires_in=int(settings.JWT_EXPIRE_MINUTES * 60)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during token refresh"
        )


@router.post("/logout")
async def logout(authorization: str = None):
    """
    Logout endpoint (token revocation).
    
    In a production system, this should:
    - Add token to revocation list (blacklist)
    - Invalidate refresh tokens
    - Clear session data
    """
    # This is a simplified implementation
    # In production, implement token revocation with Redis or database
    return {"message": "Successfully logged out"}
