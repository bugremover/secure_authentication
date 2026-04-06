# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <jwt_token>
```

## Endpoints

### Health Check

#### GET `/`
Health check endpoint.

**Response (200):**
```json
{
  "status": "healthy",
  "message": "Secure Authentication & Access Control API",
  "version": "1.0.0"
}
```

#### GET `/health`
Health status endpoint.

**Response (200):**
```json
{
  "status": "ok",
  "message": "Service is running"
}
```

---

## Authentication Endpoints

### POST `/auth/register`
Register a new user.

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePassword123!"
}
```

**Validation Rules:**
- Username: 3-50 characters, alphanumeric + underscore + hyphen
- Email: Valid email format
- Password: 8-72 characters, must contain:
  - Uppercase letter
  - Lowercase letter
  - Digit
  - Special character (!@#$%^&*()_+-=[]{}|;:,.<>?)

**Response (201):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "is_active": true,
  "created_at": "2024-09-15T10:30:00"
}
```

**Responses (400/422):**
```json
{
  "error": "Username must be at least 3 characters",
  "status_code": 422
}
```

**Errors:**
- `400` - Username already taken
- `400` - Email already registered
- `422` - Validation error (invalid format, weak password, etc.)

---

### POST `/auth/login`
Authenticate and receive JWT tokens.

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "SecurePassword123!"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900
}
```

**Response (401):**
```json
{
  "error": "Invalid credentials",
  "status_code": 401
}
```

**Response (403) - Account Locked:**
```json
{
  "error": "Account temporarily locked due to too many failed login attempts",
  "status_code": 403
}
```

**Error Scenarios:**
- User not found: "Invalid credentials" (generic)
- Wrong password: "Invalid credentials" (generic)
- Account locked: Specific message
- Too many attempts: Account locked for 15 minutes

---

### POST `/auth/refresh`
Refresh access token using refresh token.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900
}
```

**Response (401):**
```json
{
  "error": "Invalid or expired refresh token",
  "status_code": 401
}
```

---

### POST `/auth/logout`
Logout (invalidate tokens).

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "message": "Successfully logged out"
}
```

**Notes:** In production, implement token revocation list.

---

## Protected Endpoints

### GET `/protected/admin`
Admin-only protected resource.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "message": "This is an admin-only resource",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "data": {
    "admin_data": "sensitive information"
  }
}
```

**Response (401):**
```json
{
  "error": "Missing or invalid token",
  "status_code": 401
}
```

**Response (403):**
```json
{
  "error": "Admin access required",
  "status_code": 403
}
```

---

### GET `/protected/data`
User-accessible protected resource requiring READ_DATA permission.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "message": "This is protected user data",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "data": {
    "user_data": "accessible to authenticated users"
  }
}
```

**Response (403):**
```json
{
  "error": "Permission denied",
  "status_code": 403
}
```

---

### GET `/protected/secure-data`
Secure data endpoint with RBAC.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "role": "user",
  "permissions": [
    "read:data",
    "write:data",
    "read:user"
  ],
  "secure_data": "Only accessible to authenticated users"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Invalid request",
  "status_code": 400
}
```

### 401 Unauthorized
```json
{
  "error": "Invalid credentials",
  "status_code": 401
}
```

### 403 Forbidden
```json
{
  "error": "Permission denied",
  "status_code": 403
}
```

### 422 Unprocessable Entity
```json
{
  "error": "Validation error message",
  "status_code": 422
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "status_code": 500
}
```

---

## Token Structure

### Access Token Claims

```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "iat": 1694779800,
  "exp": 1694780700,
  "type": "access"
}
```

### Refresh Token Claims

```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "iat": 1694779800,
  "exp": 1695384600,
  "type": "refresh"
}
```

---

## Rate Limiting

**Not Implemented in Demo** - Add in production:

- 10 failed login attempts per minute → Temporary block
- 5 failed login attempts total → Account lockout
- Token refresh: No limit (depends on refresh token validity)

---

## CORS Headers

**Allowed Origins:** * (configurable)
**Allowed Methods:** GET, POST, PUT, DELETE, OPTIONS
**Allowed Headers:** * (configurable)

---

## Security Best Practices

1. **Use HTTPS Only** - Never transmit tokens over HTTP
2. **Secure Token Storage** - Use HttpOnly cookies
3. **Short Expiration** - Access tokens expire in 15 minutes
4. **Token Refresh** - Use refresh tokens to get new access tokens
5. **Input Validation** - All inputs validated server-side
6. **Error Messages** - Generic messages prevent information leakage
7. **Account Lockout** - Protection against brute force
8. **Audit Logging** - Log all authentication events

---

## Testing with cURL

### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePassword123!"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePassword123!"
  }'
```

### Access Protected Resource
```bash
curl -X GET http://localhost:8000/protected/data \
  -H "Authorization: Bearer <access_token>"
```

### Refresh Token
```bash
curl -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

---

## Rate Limiting Configuration

**Current Settings:**
- Max login attempts: 5
- Lockout duration: 15 minutes
- Access token expiration: 15 minutes
- Refresh token expiration: 7 days

---

## Changelog

### Version 1.0.0
- Initial release
- JWT authentication
- Bcrypt password hashing
- RBAC system
- Account lockout
- PQC framework
