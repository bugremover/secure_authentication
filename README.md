# Secure Authentication & Access Control System

A comprehensive authentication system demonstrating security best practices, including JWT tokens, bcrypt password hashing, role-based access control (RBAC), and post-quantum cryptography exploration.

## Features

### Core Authentication
- **JWT Tokens**: Secure token-based authentication with token expiration and refresh mechanisms
- **Bcrypt Hashing**: Robust password hashing using bcrypt with security parameters
- **Role-Based Access Control (RBAC)**: Fine-grained permission system with user roles
- **Secure Coding Practices**:
  - Input sanitization and validation
  - Constant-time comparisons to prevent timing attacks
  - Protection against SQL injection and XSS
  - Secure session management

### Database Layer
- **Persistent Storage**: SQLite for development, PostgreSQL for production
- **SQLAlchemy ORM**: Type-safe database operations with automatic query building
- **Connection Pooling**: Efficient connection management for high-traffic scenarios
- **Data Integrity**: Unique constraints on username and email, indexed lookups

### C Implementation
- Low-level cryptographic operations
- Constant-time comparison functions
- Protected memory operations
- Performance-critical security functions

### Post-Quantum Cryptography
- Experimental key exchange mechanisms using Kyber
- Research into quantum-resistant algorithms
- Hybrid classical-quantum approaches

## Project Structure

```
secure_authentication/
├── src/
│   ├── python/
│   │   ├── main.py                 # FastAPI application entry point
│   │   ├── auth/
│   │   │   ├── jwt_handler.py      # JWT token management
│   │   │   ├── password_hasher.py  # Bcrypt password operations
│   │   │   └── rbac.py             # Role-based access control
│   │   ├── crypto/
│   │   │   ├── secure_ops.py       # C integration and safe crypto ops
│   │   │   └── pqc.py              # Post-quantum cryptography
│   │   ├── models/
│   │   │   ├── user.py             # User model and database
│   │   │   └── role.py             # Role and permission models
│   │   ├── routes/
│   │   │   ├── auth.py             # Authentication endpoints
│   │   │   ├── users.py            # User management endpoints
│   │   │   └── protected.py        # Protected resource endpoints
│   │   └── config.py               # Configuration management
│   ├── c/
│   │   ├── secure_crypto.c         # C cryptographic functions
│   │   ├── secure_crypto.h         # Header file
│   │   ├── constant_time.c         # Constant-time operations
│   │   └── Makefile                # Build configuration
├── tests/
│   ├── test_auth.py                # Authentication tests
│   ├── test_rbac.py                # RBAC tests
│   ├── test_crypto.py              # Cryptography tests
│   └── test_security.py            # Security vulnerability tests
├── docs/
│   ├── ARCHITECTURE.md             # System architecture
│   ├── SECURITY.md                 # Security considerations
│   └── API.md                      # API documentation
└── requirements.txt               # Python dependencies
```

## Installation

1. Clone or extract the project
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize the database (creates tables and sample data):
   ```bash
   python init_database.py reset
   ```
   
   **Database Options:**
   - **SQLite** (default): Stored in `auth.db`, perfect for development
   - **PostgreSQL**: Set environment variable `DATABASE_URL=postgresql://user:pass@localhost:5432/auth_db`
   
   See [DATABASE_INTEGRATION.md](DATABASE_INTEGRATION.md) for more options.

4. Build C extension (optional):
   ```bash
   cd src/c
   make
   ```

## Usage

### Start the Authentication Server

```bash
cd src/python
python -m uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

**Swagger UI:** http://localhost:8000/docs  
**ReDoc:** http://localhost:8000/redoc

### API Endpoints

#### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token
- `POST /auth/refresh` - Refresh JWT token
- `POST /auth/logout` - Logout (invalidate token)

#### Users
- `GET /users/me` - Get current user info
- `GET /users/{user_id}` - Get user details (admin only)
- `DELETE /users/{user_id}` - Delete user (admin only)

#### Protected Resources
- `GET /protected/admin` - Admin-only resource
- `GET /protected/data` - Role-based access resource

## Security Features

### Password Security
- bcrypt with work factor 12
- Salt generation per password
- No plaintext password storage

### Token Security
- HS256 algorithm for JWT signing
- Short expiration times (15 minutes)
- Refresh token rotation
- Token revocation support

### Input Security
- Strict input validation
- Email format validation
- Username length and character validation
- SQL injection prevention through ORM

### Timing Attack Prevention
- Constant-time string comparisons
- Consistent response times
- No early exits on authentication failure

### Session Security
- Secure session storage
- Session timeout enforcement
- CSRF protection mechanisms

## Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

Run security tests:

```bash
python -m pytest tests/test_security.py -v
```

## Post-Quantum Cryptography

The system includes experimental PQC implementations:

```python
from src.python.crypto.pqc import KyberKeyExchange

# Generate quantum-resistant key pairs
kex = KyberKeyExchange()
public_key = kex.generate_keypair()
shared_secret = kex.encapsulate(public_key)
```

## Best Practices Implemented

1. **Secure Defaults**: All security settings use secure defaults
2. **Defense in Depth**: Multiple layers of security controls
3. **Principle of Least Privilege**: Minimal required permissions
4. **Fail Securely**: Errors don't leak security information
5. **Black Box**: Security implementation details not exposed
6. **Input Validation**: All inputs validated and sanitized
7. **Output Encoding**: Proper encoding to prevent injection
8. **Cryptographic Agility**: Support for algorithm upgrades

## Performance Considerations

- C extension for performance-critical cryptographic operations
- Efficient JWT validation
- Optimized database queries with role-based filtering
- Caching for role and permission lookups

## Contributing

When extending the system:
1. Follow secure coding practices
2. Add tests for all new features
3. Use constant-time comparisons for security-critical operations
4. Document security implications
5. Never commit credentials or secrets

## References

- OWASP Authentication Cheat Sheet
- NIST Password Guidelines (SP 800-63B)
- RFC 7519 - JSON Web Tokens
- Post-Quantum Cryptography Standardization

## License

MIT License
