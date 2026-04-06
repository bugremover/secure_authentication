# Database Integration & Deployment Guide

## Overview

The Secure Authentication & Access Control System now supports **persistent database storage** with both SQLite (for development) and PostgreSQL (for production).

## Database Architecture

### Storage Layer Transformation

**Before (In-Memory):**
- All user data stored in Python dictionary
- Data lost on server restart
- Not suitable for production

**After (Database-Backed):**
```
FastAPI Routes → SQLAlchemy ORM → Database (SQLite/PostgreSQL)
                  ↓
            UserRepository
                  ↓
            User Model with SQLAlchemy
```

## Quick Start

### Development (SQLite)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize database
python init_database.py reset

# 3. Run server
cd src/python
python -m uvicorn main:app --reload
```

### Production (PostgreSQL)

```bash
# 1. Start PostgreSQL (via Docker)
docker-compose up -d postgres

# 2. Configure environment
export DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db

# 3. Initialize database
python init_database.py reset

# 4. Run server
cd src/python
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

## Files Modified

| File | Changes | Purpose |
|------|---------|---------|
| `requirements.txt` | Added SQLAlchemy, psycopg3, alembic, python-dotenv | Database ORM and PostgreSQL support |
| `src/python/database.py` | **NEW** | SQLAlchemy setup, session management, initialization |
| `src/python/config.py` | Added DATABASE_URL configuration | Environment-based DB selection |
| `src/python/models/user.py` | Replaced dataclass with SQLAlchemy ORM | Persistent storage with ORM |
| `src/python/routes/auth.py` | Added db: Session dependency injection | Database operations in endpoints |
| `src/python/routes/protected.py` | Added db: Session dependency injection | Database operations in endpoints |
| `src/python/main.py` | Added init_db() on startup | Database initialization |
| `init_database.py` | **NEW** | Database creation and seeding script |
| `.env.example` | **NEW** | Environment configuration template |
| `docker-compose.yml` | **NEW** | PostgreSQL + API containerization |
| `Dockerfile` | **NEW** | Multi-stage build for production |
| `POSTGRESQL.md` | **NEW** | Complete PostgreSQL setup guide |

## Key Features

### SQLAlchemy ORM
- Type-safe database operations
- Automatic query building
- Connection pooling
- Migration support via Alembic

### User Model Updates
```python
class User(Base):
    __tablename__ = "users"
    
    user_id: String(36) - UUID primary key
    username: String(50) - Unique, indexed
    email: String(255) - Unique, indexed
    password_hash: String(255) - Bcrypt hash
    is_active: Boolean - Account status
    created_at: DateTime - Account creation
    updated_at: DateTime - Last modification
    login_attempts: Integer - Failed login count (for lockout)
    locked_until: DateTime - Account lockout expiration
    user_metadata: JSON - Additional user data
```

### Dependency Injection Pattern
```python
@router.post("/auth/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    user = user_repo.get_by_username(request.username)
```

## Database Selection

### SQLite (Development)
- **File:** `auth.db` in current directory
- **Use:** Local development, testing
- **Auto-initialization:** Yes
- **Connection:** Immediate, no setup required

### PostgreSQL (Production)
- **Port:** 5432 (default)
- **Setup:** Docker, cloud provider, or manual installation
- **Connection String:** `postgresql://user:password@host:port/database`
- **Requirements:** User account, database, network access

## Configuration

### Method 1: Environment Variables
```bash
# Use SQLite (default)
export DATABASE_URL=sqlite:///./auth.db

# Use PostgreSQL
export DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db
```

### Method 2: .env File
```bash
cp .env.example .env
# Edit .env with your database credentials
```

### Method 3: Export DATABASE_URL
```bash
export USE_POSTGRESQL=True
export POSTGRES_USER=authuser
export POSTGRES_PASSWORD=secure_password_123
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
export POSTGRES_DB=auth_db
```

## Deployment Targets

### Local Docker
```bash
docker-compose up -d
# Both PostgreSQL and API start automatically
```

### Cloud Providers
- **AWS:** RDS PostgreSQL instance
- **Azure:** Azure PostgreSQL Database
- **Google Cloud:** Cloud SQL
- **Heroku:** Add-on PostgreSQL

See `POSTGRESQL.md` for detailed instructions.

## Data Persistence Features

### Session Management
- Database sessions created per-request
- Automatic rollback on errors
- Connection pooling (10-40 connections)
- Health checks on connections

### User Operations
- ✅ Create user with duplicate checks
- ✅ Get user by ID, username, email
- ✅ Update user (login attempts, lockout)
- ✅ Delete user
- ✅ List all users
- ✅ Check username/email availability

### Security Preserved
- Passwords still hashed with bcrypt (work factor 12)
- Constant-time comparisons
- Account lockout after 5 failed attempts
- No plaintext passwords stored or logged

## Performance Characteristics

### SQLite
- Single-file database
- Good for development and small deployments
- ~100-1000 concurrent users
- No setup required

### PostgreSQL
- Enterprise-grade database
- Horizontal scaling available
- 10,000+ concurrent users
- Advanced features (replication, backups)

### Connection Pooling
- **Pool Size:** 10 connections (typical usage)
- **Max Overflow:** 20 additional connections
- **Pool Pre-ping:** Validates connections before use
- **Benefits:** Reduced connection overhead, better resource utilization

## Testing Database

### Test with Sample Data
```bash
# Create test users
python init_database.py reset

# User 1: john_doe / SecurePassword123! (USER role)
# User 2: admin_user / AdminPassword123! (ADMIN role)
```

### Run Tests
```bash
# Test against running API
python test_api.py

# All 6 tests should pass with database
✓ Health Check
✓ User Registration (persisted)
✓ Authentication
✓ Protected Resources
✓ Security (wrong password)
✓ RBAC Information
```

## Migration Path

### From In-Memory to Database
1. No code changes required for existing functionality
2. All endpoints work identically
3. Data now persists across restarts
4. User can switch databases without code changes

### Upgrading Database
```bash
# SQLite to PostgreSQL
export DATABASE_URL=postgresql://user:pass@host/db
python init_database.py  # Creates new schema
python init_database.py seed  # Migrate data (optional)
```

## Troubleshooting

| Error | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'sqlalchemy'` | Missing dependency | `pip install -r requirements.txt` |
| `9000> doesn't exist` | Database not initialized | `python init_database.py reset` |
| `connection refused` | PostgreSQL not running | `docker-compose up -d postgres` |
| `duplicate key value violates unique constraint` | Username/email already exists | Use unique values in tests |

## Next Steps

1. **Testing:** Run `python test_api.py` to verify everything works
2. **Backup:** Add automated database backups for production
3. **Monitoring:** Enable query logging in production
4. **Scaling:** Use connection pooling for high traffic
5. **Migration:** Set up Alembic for schema versioning

## Performance Tuning

### Optimize Queries
```python
# Index on frequently searched fields
user = db.query(User).filter(User.username == username).first()  # Fast (indexed)
```

### Connection Pool Tuning
```python
# In database.py
engine = create_engine(
    DATABASE_URL,
    pool_size=20,        # More connections for high traffic
    max_overflow=40,     # Allow burst connections
    pool_pre_ping=True   # Prevent stale connections
)
```

### Query Monitoring
```python
# Enable in development
engine = create_engine(DATABASE_URL, echo=True)  # Logs all SQL queries
```

## Security  Considerations

- ✅ SQLAlchemy prevents SQL injection (parameterized queries)
- ✅ Password hashing unchanged (bcrypt, 12 rounds)
- ✅ Connection strings stored in environment variables
- ✅ SSL connections supported for PostgreSQL
- ✅ Non-root user in Docker containers

## Documentation

- **Full Setup:** See `POSTGRESQL.md`
- **API Reference:** See `API.md`
- **Architecture:** See `ARCHITECTURE.md`
- **Security:** See `SECURITY.md`
