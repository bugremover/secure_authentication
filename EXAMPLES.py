"""
Quick start example and usage guide for the authentication system.

Demonstrates:
1. User registration
2. Login and token acquisition
3. Accessing protected resources
4. RBAC permission checking
5. Post-quantum cryptography
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))


def example_basic_auth():
    """Example: Basic authentication flow."""
    print("=" * 60)
    print("Example 1: Basic Authentication Flow")
    print("=" * 60)
    
    from auth.password_hasher import PasswordHasher
    from auth.jwt_handler import jwt_handler
    from models.user import UserModel, user_repository
    
    # Create password hasher
    hasher = PasswordHasher(log_rounds=12)
    
    # User registration
    print("\n1. User Registration")
    password = "SecurePassword123!"
    password_hash = hasher.hash_password(password)
    print(f"   Password: {password}")
    print(f"   Hash: {password_hash[:50]}...")
    
    # Create user
    user = UserModel(
        user_id="user-001",
        username="john_doe",
        email="john@example.com",
        password_hash=password_hash
    )
    user_repository.create(user)
    print(f"   User created: {user.username}")
    
    # User login
    print("\n2. User Login")
    retrieved_user = user_repository.get_by_username("john_doe")
    password_valid = hasher.verify_password(password, retrieved_user.password_hash)
    print(f"   Password verification: {password_valid}")
    
    if password_valid:
        # Generate tokens
        access_token = jwt_handler.create_token(user.user_id)
        refresh_token = jwt_handler.create_refresh_token(user.user_id)
        print(f"   Access token: {access_token[:50]}...")
        print(f"   Refresh token: {refresh_token[:50]}...")
    
    # Token verification
    print("\n3. Token Verification")
    payload = jwt_handler.verify_token(access_token)
    print(f"   Token valid: {payload is not None}")
    print(f"   User ID from token: {payload['sub']}")
    print(f"   Token type: {payload['type']}")


def example_rbac():
    """Example: Role-based access control."""
    print("\n" + "=" * 60)
    print("Example 2: Role-Based Access Control (RBAC)")
    print("=" * 60)
    
    from auth.rbac import rbac, Role, Permission
    
    # Create users with different roles
    print("\n1. Creating Users with Different Roles")
    
    guest = rbac.create_user("guest-001", "guest_user", roles={Role.GUEST})
    print(f"   Created {guest.username} with role: {guest.roles}")
    
    user = rbac.create_user("user-001", "regular_user", roles={Role.USER})
    print(f"   Created {user.username} with role: {user.roles}")
    
    admin = rbac.create_user("admin-001", "admin_user", roles={Role.ADMIN})
    print(f"   Created {admin.username} with role: {admin.roles}")
    
    # Check permissions
    print("\n2. Checking Permissions")
    
    print(f"\n   Guest ({guest.username}):")
    print(f"     - READ_DATA: {guest.has_permission(Permission.READ_DATA)}")
    print(f"     - WRITE_DATA: {guest.has_permission(Permission.WRITE_DATA)}")
    print(f"     - DELETE_USER: {guest.has_permission(Permission.DELETE_USER)}")
    
    print(f"\n   User ({user.username}):")
    print(f"     - READ_DATA: {user.has_permission(Permission.READ_DATA)}")
    print(f"     - WRITE_DATA: {user.has_permission(Permission.WRITE_DATA)}")
    print(f"     - DELETE_USER: {user.has_permission(Permission.DELETE_USER)}")
    
    print(f"\n   Admin ({admin.username}):")
    print(f"     - READ_DATA: {admin.has_permission(Permission.READ_DATA)}")
    print(f"     - WRITE_DATA: {admin.has_permission(Permission.WRITE_DATA)}")
    print(f"     - DELETE_USER: {admin.has_permission(Permission.DELETE_USER)}")
    print(f"     - MANAGE_SYSTEM: {admin.has_permission(Permission.MANAGE_SYSTEM)}")
    
    # Custom permissions
    print("\n3. Granting Custom Permissions")
    guest.grant_permission(Permission.WRITE_DATA)
    print(f"   Granted WRITE_DATA to guest")
    print(f"   Guest can write data now: {guest.has_permission(Permission.WRITE_DATA)}")


def example_security():
    """Example: Security features."""
    print("\n" + "=" * 60)
    print("Example 3: Security Features")
    print("=" * 60)
    
    from auth.password_hasher import ConstantTimeComparison
    from models.user import UserModel
    from datetime import datetime, timedelta
    
    # Constant-time comparison
    print("\n1. Constant-Time String Comparison")
    
    secret1 = "SuperSecret123"
    secret2 = "SuperSecret123"
    secret3 = "WrongSecret456"
    
    result1 = ConstantTimeComparison.compare_strings(secret1, secret2)
    result2 = ConstantTimeComparison.compare_strings(secret1, secret3)
    
    print(f"   Comparing identical strings: {result1}")
    print(f"   Comparing different strings: {result2}")
    print("   (All comparisons take constant time - timing attack resistant)")
    
    # Account lockout
    print("\n2. Account Lockout Security")
    
    user = UserModel(
        user_id="user-002",
        username="test_user",
        email="test@example.com",
        password_hash="hash"
    )
    
    print(f"   Initial login attempts: {user.login_attempts}")
    
    # Simulate failed login attempts
    for i in range(5):
        user.increment_login_attempts()
        print(f"   After failed attempt {i+1}: {user.login_attempts} attempts")
    
    # Lock account
    lockout_time = datetime.utcnow() + timedelta(minutes=15)
    user.lock_account(lockout_time)
    
    print(f"   Account locked: {user.is_locked()}")
    print(f"   Lockout until: {user.locked_until}")


def example_pqc():
    """Example: Post-quantum cryptography."""
    print("\n" + "=" * 60)
    print("Example 4: Post-Quantum Cryptography (PQC)")
    print("=" * 60)
    
    from crypto.pqc import KyberKeyExchange, HybridKeyExchange, PostQuantumSecurity
    
    # Kyber key exchange
    print("\n1. Kyber Key Exchange (Quantum-Resistant)")
    
    kyber = KyberKeyExchange("kyber768")
    keypair = kyber.generate_keypair()
    
    print(f"   Generated Kyber keypair (kyber768)")
    print(f"   Public key size: {len(keypair['public_key'])} bytes")
    print(f"   Private key size: {len(keypair['private_key'])} bytes")
    
    # Encapsulation
    ciphertext, shared_secret = kyber.encapsulate(keypair)
    print(f"   Encapsulated shared secret")
    print(f"   Ciphertext size: {len(ciphertext)} bytes")
    print(f"   Shared secret size: {len(shared_secret)} bytes")
    
    # Hybrid key exchange
    print("\n2. Hybrid Classical-Quantum Key Exchange")
    
    hybrid = HybridKeyExchange()
    hybrid_keypair = hybrid.generate_hybrid_keypair()
    
    print(f"   Generated hybrid keypair (ECDH + Kyber)")
    print(f"   ECDH public key: {len(hybrid_keypair['ecdh_public'])} bytes")
    print(f"   Kyber public key: {len(hybrid_keypair['kyber_public'])} bytes")
    
    # Shared secret
    hybrid_secret = hybrid.establish_hybrid_shared_secret(
        hybrid_keypair['ecdh_public'],
        hybrid_keypair['kyber_public']
    )
    print(f"   Hybrid shared secret: {len(hybrid_secret)} bytes")
    
    # Security levels
    print("\n3. Post-Quantum Security Levels")
    
    levels = PostQuantumSecurity.get_security_levels()
    for variant, info in levels.items():
        print(f"\n   {variant}:")
        print(f"     - Security Level: {info['security_level']} (NIST)")
        print(f"     - Performance: {info['performance']}")
        print(f"     - Key Size: {info['key_size']}")
    
    # Risk assessment
    print("\n4. Quantum Risk Assessment")
    
    algorithms = [
        ("rsa", "RSA"),
        ("ecdsa", "ECDSA"),
        ("sha256", "SHA-256"),
        ("kyber", "Kyber")
    ]
    
    for alg_name, display_name in algorithms:
        risk = PostQuantumSecurity.assess_quantum_risk({"name": alg_name})
        print(f"   {display_name}: {risk}")


def example_input_validation():
    """Example: Input validation."""
    print("\n" + "=" * 60)
    print("Example 5: Input Validation & Sanitization")
    print("=" * 60)
    
    from routes.auth import validate_username, validate_password, validate_email
    
    print("\n1. Username Validation")
    valid_usernames = ["john_doe", "user123", "test-user"]
    invalid_usernames = ["ab", "user@domain", "user name", "<script>"]
    
    for username in valid_usernames:
        try:
            validate_username(username)
            print(f"   ✓ '{username}' - Valid")
        except ValueError as e:
            print(f"   ✗ '{username}' - {e}")
    
    for username in invalid_usernames:
        try:
            validate_username(username)
            print(f"   ✓ '{username}' - Valid")
        except ValueError as e:
            print(f"   ✗ '{username}' - {e}")
    
    print("\n2. Email Validation")
    valid_emails = ["user@example.com", "test.user@domain.co.uk"]
    invalid_emails = ["user@", "@example.com", "user@.com"]
    
    for email in valid_emails:
        try:
            validate_email(email)
            print(f"   ✓ '{email}' - Valid")
        except ValueError as e:
            print(f"   ✗ '{email}' - {e}")
    
    for email in invalid_emails:
        try:
            validate_email(email)
            print(f"   ✓ '{email}' - Valid")
        except ValueError as e:
            print(f"   ✗ '{email}' - {e}")
    
    print("\n3. Password Validation")
    valid_passwords = ["SecurePass123!", "MyPassword@2024"]
    invalid_passwords = [
        "short1!",          # Too short
        "nouppercase123!",  # No uppercase
        "NOLOWERCASE123!",  # No lowercase
        "NoDigits!",        # No digit
        "NoSpecial123"      # No special character
    ]
    
    for password in valid_passwords:
        try:
            validate_password(password)
            print(f"   ✓ Password valid (length: {len(password)})")
        except ValueError as e:
            print(f"   ✗ Password invalid: {e}")
    
    for password in invalid_passwords:
        try:
            validate_password(password)
            print(f"   ✓ Password valid")
        except ValueError as e:
            print(f"   ✗ {e}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("Secure Authentication System - Usage Examples")
    print("=" * 60)
    
    try:
        example_basic_auth()
        example_rbac()
        example_security()
        example_pqc()
        example_input_validation()
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
    
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()
