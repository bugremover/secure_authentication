# System Architecture

## Overview

The Secure Authentication & Access Control System is a comprehensive solution demonstrating enterprise-grade security practices. The architecture is built on the principle of **defense in depth** with multiple layers of security controls.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Application                      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Web Layer                         │
│  ┌──────────────┬──────────────┬────────────────────────┐   │
│  │  Auth Routes │ User Routes  │  Protected Routes      │   │
│  │  - Register  │ - Create     │  - Admin Only          │   │
│  │  - Login     │ - List       │  - User Data           │   │
│  │  - Refresh   │ - Delete     │  - Secure Resources    │   │
│  └──────────────┴──────────────┴────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
    ┌──────────┐  ┌──────────┐  ┌──────────────┐
    │ JWT Auth │  │ Password │  │   RBAC       │
    │ Handler  │  │ Hasher   │  │  System      │
    │          │  │  (Bcrypt)│  │              │
    └──────────┘  └──────────┘  └──────────────┘
         │               │               │
         └───────────────┼───────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
    ┌──────────────┐ ┌───────────┐ ┌─────────────┐
    │   User       │ │ Crypto    │ │ PQC         │
    │ Repository   │ │ Library   │ │ (Kyber)     │
    │              │ │ (C Layer) │ │             │
    └──────────────┘ └───────────┘ └─────────────┘
```

## Core Components

### 1. Authentication Layer (`auth/`)

#### JWT Handler (`jwt_handler.py`)
- Creates and validates JSON Web Tokens
- Algorithm: HS256 (HMAC with SHA-256)
- Implements token expiration and refresh mechanisms
- Separates access tokens (short-lived) from refresh tokens (long-lived)

**Security Features:**
- Token expiration (15 minutes for access, 7 days for refresh)
- Type enforcement (access vs refresh tokens)
- No sensitive data in token payload
- Cryptographically signed tokens

#### Password Hasher (`password_hasher.py`)
- Bcrypt password hashing with configurable work factor
- Default: 12 rounds (2^12 iterations)
- Prevents timing attacks with constant-time comparisons

**Security Features:**
- Salt generation per password
- Input validation (length 8-72 bytes)
- Password complexity requirements
- Bcrypt's built-in security against GPU attacks

#### RBAC System (`rbac.py`)
- Role-based access control with permissions
- Five predefined roles: Guest, User, Moderator, Admin, System
- Fine-grained permissions for different operations

**Security Features:**
- Principle of least privilege
- Role hierarchy enforcement
- Custom permission grants
- Consistent-time permission checks

### 2. Data Models (`models/`)

#### User Model
- Stores user information without password
- Tracks login attempts and account lockout
- Records creation/modification timestamps
- Supports metadata storage

**Security Features:**
- Password never stored in plaintext
- Account lockout after 5 failed attempts
- 15-minute lockout duration
- Audit trail for user changes

### 3. API Routes (`routes/`)

#### Authentication Routes (`auth.py`)
- User registration with input validation
- Login with constant-time password comparison
- Token refresh with rotation
- Logout endpoint

**Security Features:**
- Input sanitization (username, email, password)
- Account enumeration attack prevention
- Rate limiting ready (work factor 12 = slow operations)
- No information leakage on failed auth

#### Protected Routes (`protected.py`)
- Ad-min-only resources
- Role-based resource access
- Permission checking on every request

### 4. Cryptographic Layer (`crypto/`)

#### Secure Operations (`secure_ops.py`)
- Constant-time byte comparisons
- Secure random generation
- Memory zeroization
- HMAC-SHA256 operations
- C library integration for performance

#### Post-Quantum Cryptography (`pqc.py`)
- Kyber key exchange implementation
- Hybrid classical-quantum approach
- Security level information
- Migration strategy documentation

### 5. C Cryptographic Library (`c/`)

Performance-critical security operations:
- Constant-time memory comparisons
- Secure memory zeroization
- Efficient byte operations

## Data Flow

### Registration Flow
```
User Input
    ↓
Input Validation
    ├─ Username format check
    ├─ Email format check
    └─ Password complexity check
    ↓
Database Check
    ├─ Username uniqueness
    └─ Email uniqueness
    ↓
Password Hashing (Bcrypt)
    ├─ Salt generation
    └─ Hash computation (2^12 iterations)
    ↓
User Creation
    ├─ Store in repository
    └─ Create RBAC user with USER role
    ↓
Response to Client
```

### Login Flow
```
User Credentials
    ↓
Username Lookup
    └─ No early exit (prevent enumeration)
    ↓
Constant-Time Password Verification
    ├─ Compare with bcrypt hash
    └─ Maintain consistent timing
    ↓
Account Status Check
    ├─ Is account locked?
    ├─ Is account active?
    └─ Check login attempts
    ↓
JWT Token Generation
    ├─ Access token (15 min)
    ├─ Refresh token (7 days)
    └─ Sign with HMAC-SHA256
    ↓
Response to Client
```

### Protected Resource Access
```
HTTP Request with JWT
    ↓
JWT Signature Verification
    └─ Validate HMAC-SHA256 signature
    ↓
Token Expiration Check
    ├─ Validate exp claim
    └─ Reject if expired
    ↓
User Lookup
    └─ Retrieve user from repository
    ↓
RBAC Role/Permission Check
    ├─ Get user's roles
    ├─ Get user's permissions
    └─ Constant-time check
    ↓
Resource Access
    └─ Return resource or 403 Forbidden
```

## Security Principles Implemented

### 1. Defense in Depth
Multiple security layers ensure that a breach in one layer doesn't compromise the system.

### 2. Principle of Least Privilege
- Users have minimal required permissions
- Roles explicitly grant permissions
- Permissions checked on every access

### 3. Fail Securely
- Errors don't leak security information
- Failed auth doesn't reveal user existence
- Consistent error messages

### 4. Secure by Default
- Secure settings used by default
- Opt-in for less secure options
- No hardcoded credentials

### 5. Input Validation
- All inputs validated and sanitized
- Whitelist-based validation
- Error messages don't reveal reasons

### 6. Cryptographic Agility
- Algorithms can be upgraded
- Multiple algorithm support planned
- PQC ready

## Performance Considerations

### Bcrypt Hashing
- 2^12 iterations = ~100-200ms per operation
- Acceptable for authentication (minimal per-login impact)
- Prevents GPU/ASIC brute force attacks

### JWT Verification
- HMAC-SHA256 verification is fast
- Validation on every request
- Stateless authentication (no DB lookups for token validation)

### RBAC Permission Checking
- In-memory role/permission lookups
- Constant-time comparison ensures predictable performance
- Caching recommended for large deployments

### C Extension
- Performance-critical operations offloaded to C
- Fallback to Python if C library unavailable
- Minimal overhead for security operations

## Scalability

### Database Considerations
- Currently in-memory storage (demo)
- Production: Use persistent database
- Implement token revocation list (Redis recommended)

### Session Management
- Stateless token-based approach
- Horizontal scaling ready
- No server-side session state

### State Synchronization
- No cross-server state
- Token validation is CPU-only
- Can duplicate to multiple servers

## Post-Quantum Readiness

### Current Implementation
- Hybrid key exchange support
- Kyber key exchange interface
- PQC algorithm information

### Migration Path
1. Install liboqs library
2. Use KyberKeyExchange instead of simulated version
3. Include Kyber ciphertexts in session establishment
4. Maintain backward compatibility with classical ECDH

## Cryptographic Algorithms

| Component | Algorithm | Security Level |
|-----------|-----------|-----------------|
| Password Hashing | Bcrypt | 128+ bits |
| Token Signing | HMAC-SHA256 | 128 bits |
| Random Generation | /dev/urandom | OS dependent |
| PQC KEX | Kyber768 | 192 bits (classical + quantum) |
| Constant-Time Ops | XOR-based | Timing invariant |

## Future Enhancements

1. **Multi-Factor Authentication (MFA)**
   - TOTP support
   - Hardware security keys

2. **Advanced RBAC**
   - Attribute-based access control (ABAC)
   - Dynamic policy evaluation

3. **Audit Logging**
   - Centralized audit trail
   - Immutable event log

4. **Full PQC Integration**
   - Kyber for key exchange
   - Dilithium for signatures
   - Hybrid deployment

5. **Rate Limiting**
   - Per-user rate limits
   - IP-based throttling
   - DDoS protection
