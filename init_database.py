#!/usr/bin/env python3
"""Database initialization script - creates tables and test data."""

import os
import sys
import logging

# Add src/python directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'python'))

from database import init_db, drop_db, SessionLocal
from models.user import User
from auth.password_hasher import PasswordHasher
from auth.rbac import rbac, Role
from config import settings
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_sample_users():
    """Create sample users for testing."""
    db = SessionLocal()
    password_hasher = PasswordHasher(log_rounds=settings.BCRYPT_LOG_ROUNDS)
    
    try:
        # Sample user 1 - Regular user
        user1 = User(
            user_id=str(uuid.uuid4()),
            username="john_doe",
            email="john@example.com",
            password_hash=password_hasher.hash_password("SecurePassword123!"),
            is_active=True
        )
        db.add(user1)
        db.commit()
        
        # Create RBAC profile for user1
        rbac.create_user(user1.user_id, user1.username, roles={Role.USER})
        
        logger.info(f"✓ Created sample user: {user1.username}")
        
        # Sample user 2 - Admin user
        user2 = User(
            user_id=str(uuid.uuid4()),
            username="admin_user",
            email="admin@example.com",
            password_hash=password_hasher.hash_password("AdminPassword123!"),
            is_active=True
        )
        db.add(user2)
        db.commit()
        
        # Create RBAC profile for user2
        rbac.create_user(user2.user_id, user2.username, roles={Role.ADMIN})
        
        logger.info(f"✓ Created sample user: {user2.username}")
        
        logger.info("\nSample Users Created:")
        logger.info("  User 1: john_doe / SecurePassword123!")
        logger.info("  User 2: admin_user / AdminPassword123!")
        
    except Exception as e:
        logger.error(f"Error creating sample users: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Initialize database."""
    logger.info("=" * 60)
    logger.info("Database Initialization Script")
    logger.info("=" * 60)
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "drop":
            logger.warning("Dropping all tables...")
            drop_db()
            logger.info("✓ All tables dropped")
            return
        
        elif command == "reset":
            logger.warning("Resetting database (drop and recreate)...")
            drop_db()
            init_db()
            create_sample_users()
            logger.info("✓ Database reset complete")
            return
        
        elif command == "seed":
            logger.info("Creating sample users...")
            create_sample_users()
            logger.info("✓ Sample users created")
            return
    
    # Default: create tables if they don't exist
    logger.info("Initializing database...")
    init_db()
    logger.info("✓ Database initialized successfully")
    
    logger.info(f"\nDatabase Configuration:")
    logger.info(f"  URL: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL}")
    logger.info(f"  Type: {'PostgreSQL' if 'postgresql' in settings.DATABASE_URL else 'SQLite'}")
    
    logger.info("\nUsage: python init_database.py [command]")
    logger.info("  Commands:")
    logger.info("    (no args)  - Initialize database (create tables)")
    logger.info("    reset      - Drop and recreate all tables, add sample data")
    logger.info("    drop       - Drop all tables")
    logger.info("    seed       - Create sample users only")


if __name__ == "__main__":
    main()
