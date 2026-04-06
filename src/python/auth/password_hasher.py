"""Password hashing utilities using bcrypt."""

import bcrypt
from typing import Tuple


class PasswordHasher:
    """Secure password hashing using bcrypt."""
    
    def __init__(self, log_rounds: int = 12):
        """
        Initialize password hasher.
        
        Args:
            log_rounds: Bcrypt work factor (higher = slower = more secure).
                       12 is recommended, 10 is minimum acceptable.
        """
        if log_rounds < 10:
            raise ValueError("log_rounds must be at least 10")
        if log_rounds > 31:
            raise ValueError("log_rounds must not exceed 31")
        
        self.log_rounds = log_rounds
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password: Plain text password to hash.
        
        Returns:
            Bcrypt hash of the password.
        
        Raises:
            ValueError: If password is empty or invalid.
        """
        if not password or not isinstance(password, str):
            raise ValueError("Password must be a non-empty string")
        
        if len(password) > 72:
            raise ValueError("Password exceeds bcrypt maximum length (72 bytes)")
        
        # Generate salt and hash
        salt = bcrypt.gensalt(rounds=self.log_rounds)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash using constant-time comparison.
        
        This function uses bcrypt's constant-time comparison to prevent
        timing attacks where an attacker could determine password correctness
        by measuring response time.
        
        Args:
            password: Plain text password to verify.
            password_hash: Bcrypt hash to verify against.
        
        Returns:
            True if password matches hash, False otherwise.
        """
        if not password or not isinstance(password, str):
            return False
        
        if not password_hash or not isinstance(password_hash, str):
            return False
        
        try:
            # bcrypt.checkpw performs constant-time comparison
            return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except (ValueError, TypeError):
            # Invalid hash format - return False without early exit
            return False


class ConstantTimeComparison:
    """Constant-time string comparison to prevent timing attacks."""
    
    @staticmethod
    def compare_strings(a: str, b: str) -> bool:
        """
        Compare two strings in constant time.
        
        This prevents timing attacks where response time differences
        could reveal information about the strings being compared.
        
        Args:
            a: First string to compare.
            b: Second string to compare.
        
        Returns:
            True if strings are equal, False otherwise.
        """
        if not isinstance(a, str) or not isinstance(b, str):
            return False
        
        # Convert to bytes for comparison
        a_bytes = a.encode('utf-8')
        b_bytes = b.encode('utf-8')
        
        # Perform constant-time comparison
        # Use XOR to ensure all bytes are compared regardless of mismatch position
        if len(a_bytes) != len(b_bytes):
            # Still compare all bytes to maintain constant time
            result = len(a_bytes) ^ len(b_bytes)
            for i in range(min(len(a_bytes), len(b_bytes))):
                result |= a_bytes[i] ^ b_bytes[i]
            return False
        
        # Compare all bytes XOR-ing them together
        result = 0
        for x, y in zip(a_bytes, b_bytes):
            result |= x ^ y
        
        return result == 0
    
    @staticmethod
    def compare_bytes(a: bytes, b: bytes) -> bool:
        """
        Compare two byte strings in constant time.
        
        Args:
            a: First bytes to compare.
            b: Second bytes to compare.
        
        Returns:
            True if bytes are equal, False otherwise.
        """
        if not isinstance(a, bytes) or not isinstance(b, bytes):
            return False
        
        if len(a) != len(b):
            result = len(a) ^ len(b)
            for i in range(min(len(a), len(b))):
                result |= a[i] ^ b[i]
            return False
        
        result = 0
        for x, y in zip(a, b):
            result |= x ^ y
        
        return result == 0
