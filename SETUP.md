# Installation & Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 2. Build C Extension (Optional)

```bash
cd src/c
make
cd ../..
```

### 3. Set Environment Variables

```bash
# For development
export JWT_SECRET_KEY="your-32-character-secret-key"
export DEBUG="True"
```

Windows (PowerShell):
```powershell
$env:JWT_SECRET_KEY="your-32-character-secret-key"
$env:DEBUG="False"
```

### 4. Run the Application

```bash
cd src/python
python main.py
```

The API will be available at `http://localhost:8000`

### 5. Access API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_auth.py -v

# Run with coverage
python -m pytest tests/ --cov=src/python --cov-report=html
```

## Running Examples

```bash
# Run example usage
python EXAMPLES.py
```

## Project Structure

```
secure_authentication/
├── src/
│   ├── python/
│   │   ├── auth/               # Authentication and RBAC
│   │   ├── crypto/             # Cryptographic operations
│   │   ├── models/             # Data models
│   │   ├── routes/             # API endpoints
│   │   ├── config.py           # Configuration
│   │   └── main.py             # FastAPI app entry point
│   └── c/
│       ├── secure_crypto.c     # C cryptographic library
│       ├── secure_crypto.h     # Header file
│       └── Makefile            # Build configuration
├── tests/
│   ├── test_auth.py            # Authentication tests
│   ├── test_rbac.py            # RBAC tests
│   ├── test_crypto.py          # PQC tests
│   └── test_security.py        # Security tests
├── docs/
│   ├── ARCHITECTURE.md         # System architecture
│   ├── SECURITY.md             # Security considerations
│   └── API.md                  # API documentation
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore file
├── README.md                   # Project documentation
└── EXAMPLES.py                 # Usage examples
```

## Configuration

Edit `src/python/config.py` to customize:

```python
# JWT Settings
JWT_ALGORITHM = "HS256"
JWT_SECRET_KEY = "your-secret-key"
JWT_EXPIRE_MINUTES = 15

# Bcrypt Settings
BCRYPT_LOG_ROUNDS = 12

# Server Settings
HOST = "0.0.0.0"
PORT = 8000
DEBUG = False

# Security Settings
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15
```

## Production Deployment

### Security Checklist

- [ ] Change `JWT_SECRET_KEY` to a strong random value
- [ ] Set `DEBUG = False`
- [ ] Use HTTPS/TLS for all connections
- [ ] Set strong CORS origins
- [ ] Implement token revocation list (Redis)
- [ ] Enable request logging
- [ ] Set up monitoring and alerting
- [ ] Use a production-grade database
- [ ] Configure rate limiting
- [ ] Set up automated backups

### Deployment Steps

```bash
# 1. Install production dependencies
pip install -r requirements.txt
pip install gunicorn

# 2. Build C extension
cd src/c && make && cd ../..

# 3. Set environment variables
export JWT_SECRET_KEY="strong-random-key-here"
export DATABASE_URL="production-database-url"
export DEBUG="False"

# 4. Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 src.python.main:app
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y gcc make

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY src/ ./src/
COPY docs/ ./docs/

# Build C extension
WORKDIR /app/src/c
RUN make
WORKDIR /app

# Set environment
ENV JWT_SECRET_KEY=set-in-production
ENV DEBUG=False

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "-m", "uvicorn", "src.python.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Troubleshooting

### Issue: Import errors
**Solution:** Ensure `PYTHONPATH` includes the `src/python` directory:
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/secure_authentication/src/python"
```

### Issue: C library not loading
**Solution:** Build the C extension:
```bash
cd src/c
make clean
make
```

### Issue: Port already in use
**Solution:** Change the port in `config.py` or use environment variable:
```bash
PORT=8001 python src/python/main.py
```

### Issue: JWT_SECRET_KEY error
**Solution:** Set the environment variable:
```bash
export JWT_SECRET_KEY="your-32-character-minimum-secret-key"
```

## Performance Optimization

### For Production:

1. **Bcrypt Optimization:**
   - Reduce log_rounds to 10 if using high-end hardware
   - Consider async password hashing for web workers

2. **Database Optimization:**
   - Add indexes on username and email
   - Cache user data when possible
   - Use connection pooling

3. **Caching:**
   - Cache role/permission data
   - Implement Redis for faster lookups
   - Cache public key information

4. **Monitoring:**
   - Monitor authentication latency
   - Track failed login attempts
   - Alert on suspicious patterns

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Bcrypt Library](https://github.com/pyca/bcrypt)
- [JWT Specification](https://tools.ietf.org/html/rfc7519)
- [OWASP Security](https://owasp.org/)
