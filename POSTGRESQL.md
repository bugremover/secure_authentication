# PostgreSQL Deployment Guide

## Quick Start with Docker

### 1. Using Docker Compose (Recommended)

Create a `docker-compose.yml` in your project root:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: auth_db
    environment:
      POSTGRES_USER: authuser
      POSTGRES_PASSWORD: secure_password_123
      POSTGRES_DB: auth_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U authuser"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
```

### 2. Start PostgreSQL

```bash
docker-compose up -d
```

### 3. Configure Your Application

Create a `.env` file:

```env
DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db
DEBUG=False
JWT_SECRET_KEY=your_secure_jwt_key_here
```

Or set environment variables:

```bash
export DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db
```

### 4. Initialize Database

```bash
python init_database.py reset
```

### 5. Run the Application

```bash
cd src/python
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

## Manual PostgreSQL Installation

### Windows

1. Download PostgreSQL 16 from https://www.postgresql.org/download/windows/
2. Run installer and note the password you set for `postgres` user
3. During installation, ensure port 5432 is available
4. After installation, update your `.env`:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/auth_db
```

### Linux (Ubuntu/Debian)

```bash
# Install PostgreSQL
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib -y

# Start service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql <<EOF
CREATE USER authuser WITH PASSWORD 'secure_password_123';
CREATE DATABASE auth_db OWNER authuser;
GRANT ALL PRIVILEGES ON DATABASE auth_db TO authuser;
\q
EOF

# Update .env
export DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db
```

### macOS (with Homebrew)

```bash
# Install PostgreSQL
brew install postgresql

# Start service
brew services start postgresql

# Create database and user
createuser -P authuser  # Enter password: secure_password_123
createdb -O authuser auth_db

# Update .env
export DATABASE_URL=postgresql://authuser:secure_password_123@localhost:5432/auth_db
```

## Verifying PostgreSQL Connection

```bash
# Test connection
psql postgresql://authuser:secure_password_123@localhost:5432/auth_db -c "SELECT version();"

# Or using psql directly
psql -U authuser -d auth_db -h localhost -p 5432
```

## Production Deployment

### Azure PostgreSQL

1. Create Azure PostgreSQL Database:
```bash
az postgres server create \
  --resource-group myResourceGroup \
  --name myserver \
  --location eastus \
  --admin-user authuser \
  --admin-password secure_password_123 \
  --sku-name B_Gen5_1
```

2. Update environment:
```env
DATABASE_URL=postgresql://authuser:secure_password_123@myserver.postgres.database.azure.com:5432/auth_db?sslmode=require
```

### AWS RDS

1. Create RDS PostgreSQL instance in AWS Console
2. Configure security groups to allow port 5432
3. Get connection endpoint: `your-db-instance.xxxxx.region.rds.amazonaws.com`
4. Update environment:
```env
DATABASE_URL=postgresql://authuser:secure_password_123@your-db-instance.xxxxx.region.rds.amazonaws.com:5432/auth_db?sslmode=require
```

### Heroku

1. Add PostgreSQL add-on:
```bash
heroku addons:create heroku-postgresql:standard-0 --app your-app
```

2. Get connection string:
```bash
heroku config:get DATABASE_URL --app your-app
```

3. Deploy:
```bash
git push heroku main
```

## Migration and Backup

### Backup Database

```bash
# Backup to file
pg_dump postgresql://authuser:secure_password_123@localhost:5432/auth_db > backup.sql

# Restore from backup
psql postgresql://authuser:secure_password_123@localhost:5432/auth_db < backup.sql
```

### Upgrade SQLAlchemy Models

The system uses SQLAlchemy ORM. When you modify models:

```python
# In models/user.py - make your changes
# Then initialize database to update schema:
python init_database.py reset
```

For production with existing data, use Alembic migrations:

```bash
pip install alembic
alembic init migrations
alembic revision --autogenerate -m "Add new column"
alembic upgrade head
```

## Performance Optimization

### Connection Pooling

SQLAlchemy automatically pools connections. For production, configure:

```python
# In database.py
engine = create_engine(
    DATABASE_URL,
    pool_size=20,           # Default connections in pool
    max_overflow=40,        # Max additional connections
    pool_pre_ping=True,     # Verify connections before use
    echo=False              # Disable query logging in production
)
```

### Indexes

Current indexes on users table:
- `username` (unique, indexed for fast lookups)
- `email` (unique, indexed for fast lookups)

For additional queries, add indexes to `models/user.py`:

```python
is_active = Column(Boolean, index=True)  # If querying many by active status
```

## Monitoring

### Check Database Size

```bash
psql postgresql://authuser:secure_password_123@localhost:5432/auth_db -c "SELECT pg_size_pretty(pg_database_size('auth_db'));"
```

### Monitor Connections

```bash
psql postgresql://authuser:secure_password_123@localhost:5432/auth_db -c "SELECT count(*) as count FROM pg_stat_activity WHERE datname = 'auth_db';"
```

### Enable Query Logging

In `database.py`, set `echo=True` for development:

```python
engine = create_engine(DATABASE_URL, echo=True)
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "connection refused" | Verify PostgreSQL is running: `pg_isready` |
| "password authentication failed" | Check credentials in DATABASE_URL |
| "SSL certificate problem" | Add `sslmode=disable` to connection string (dev only) |
| "too many connections" | Increase `max_connections` in postgresql.conf |
| "database does not exist" | Run `python init_database.py` to create schema |

## Support

- SQLAlchemy Docs: https://docs.sqlalchemy.org/
- PostgreSQL Docs: https://www.postgresql.org/docs/
- Python psycopg: https://www.psycopg.org/
