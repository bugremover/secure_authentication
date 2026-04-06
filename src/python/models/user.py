"""User model and data management with SQLAlchemy ORM."""

from sqlalchemy import Column, String, Boolean, DateTime, Integer, JSON
from sqlalchemy.orm import Session
from database import Base
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import uuid


class User(Base):
    """SQLAlchemy User model for database."""
    
    __tablename__ = "users"
    
    user_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    login_attempts = Column(Integer, default=0, nullable=False)
    locked_until = Column(DateTime, nullable=True)
    user_metadata = Column(JSON, default={}, nullable=False)
    
    def is_locked(self) -> bool:
        """Check if user account is locked."""
        if not self.locked_until:
            return False
        return datetime.utcnow() < self.locked_until
    
    def increment_login_attempts(self) -> None:
        """Increment failed login attempts."""
        self.login_attempts += 1
        self.updated_at = datetime.utcnow()
    
    def reset_login_attempts(self) -> None:
        """Reset login attempts after successful login."""
        self.login_attempts = 0
        self.locked_until = None
        self.updated_at = datetime.utcnow()
    
    def lock_account(self, duration_minutes: int = 15) -> None:
        """Lock account for specified duration."""
        self.locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
        self.updated_at = datetime.utcnow()
    
    def to_dict(self, include_hash: bool = False) -> Dict[str, Any]:
        """Convert user to dictionary."""
        data = {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_hash:
            data["password_hash"] = self.password_hash
        
        return data


class UserRepository:
    """User repository with database operations."""
    
    def __init__(self, db: Session):
        """
        Initialize user repository.
        
        Args:
            db: SQLAlchemy database session.
        """
        self.db = db
    
    def create(self, user: User) -> User:
        """
        Create a new user.
        
        Args:
            user: User object to create.
        
        Returns:
            Created user.
        
        Raises:
            ValueError: If user already exists.
        """
        # Check if user exists
        if self.get_by_username(user.username):
            raise ValueError(f"Username '{user.username}' already taken")
        
        if self.get_by_email(user.email):
            raise ValueError(f"Email '{user.email}' already registered")
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter(User.user_id == user_id).first()
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()
    
    def update(self, user: User) -> User:
        """Update user."""
        self.db.merge(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete(self, user_id: str) -> bool:
        """Delete user by ID."""
        user = self.get_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.commit()
            return True
        return False
    
    def list_all(self) -> list[User]:
        """List all users."""
        return self.db.query(User).all()
    
    def is_username_taken(self, username: str, exclude_id: Optional[str] = None) -> bool:
        """Check if username is taken."""
        query = self.db.query(User).filter(User.username == username)
        if exclude_id:
            query = query.filter(User.user_id != exclude_id)
        return query.first() is not None
    
    def is_email_taken(self, email: str, exclude_id: Optional[str] = None) -> bool:
        """Check if email is registered."""
        query = self.db.query(User).filter(User.email == email)
        if exclude_id:
            query = query.filter(User.user_id != exclude_id)
        return query.first() is not None


# For backward compatibility - will be created per-request in routes
user_repository = None
