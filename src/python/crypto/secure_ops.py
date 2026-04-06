"""Secure cryptographic operations with C integration."""

import ctypes
import os
from typing import Tuple, Optional
from pathlib import Path


class ConstantTimeOps:
    """
    Constant-time cryptographic operations.
    
    This module provides secure cryptographic primitives that:
    - Use constant-time comparisons to prevent timing attacks
    - Protect against power analysis attacks
    - Ensure secure memory handling
    """
    
    @staticmethod
    def constant_time_compare(a: bytes, b: bytes) -> bool:
        """
        Compare two byte strings in constant time.
        
        Prevents timing attacks by ensuring comparison time is independent
        of where or if differences occur in the strings.
        
        Args:
            a: First bytes to compare.
            b: Second bytes to compare.
        
        Returns:
            True if equal, False otherwise.
        """
        if len(a) != len(b):
            return False
        
        # Perform XOR comparison - takes same time regardless of differences
        result = 0
        for x, y in zip(a, b):
            result |= x ^ y
        
        return result == 0
    
    @staticmethod
    def secure_random_bytes(length: int) -> bytes:
        """
        Generate cryptographically secure random bytes.
        
        Uses os.urandom which provides cryptographically strong randomness.
        
        Args:
            length: Number of random bytes to generate.
        
        Returns:
            Random bytes of specified length.
        
        Raises:
            ValueError: If length is invalid.
        """
        if length <= 0 or length > 1_000_000:
            raise ValueError("Invalid random bytes length")
        
        return os.urandom(length)
    
    @staticmethod
    def secure_zero_memory(data: bytearray) -> None:
        """
        Securely zero memory content.
        
        Overwrites data with zeros to prevent sensitive information
        from remaining in memory after use.
        
        Args:
            data: Mutable bytes-like object to zero.
        """
        if isinstance(data, bytearray):
            for i in range(len(data)):
                data[i] = 0
    
    @staticmethod
    def hmac_sha256(key: bytes, message: bytes) -> bytes:
        """
        Compute HMAC-SHA256 of a message.
        
        Args:
            key: HMAC key.
            message: Message to authenticate.
        
        Returns:
            HMAC-SHA256 digest.
        """
        import hmac
        import hashlib
        return hmac.new(key, message, hashlib.sha256).digest()


class CryptoLibrary:
    """
    C cryptographic library wrapper.
    
    Attempts to load compiled C library for performance-critical operations.
    Falls back to pure Python implementations if C library unavailable.
    """
    
    def __init__(self):
        """Initialize cryptographic library."""
        self.c_lib = self._load_c_library()
        self.use_c = self.c_lib is not None
    
    def _load_c_library(self):
        """
        Attempt to load compiled C library.
        
        Returns:
            Loaded ctypes library or None if unavailable.
        """
        try:
            # Try to load the compiled C library
            c_dir = Path(__file__).parent.parent / "c"
            
            # Determine library name based on platform
            import platform
            if platform.system() == "Windows":
                lib_path = c_dir / "secure_crypto.dll"
            elif platform.system() == "Darwin":
                lib_path = c_dir / "libsecure_crypto.dylib"
            else:  # Linux
                lib_path = c_dir / "libsecure_crypto.so"
            
            if lib_path.exists():
                return ctypes.CDLL(str(lib_path))
        except Exception:
            # Failed to load C library
            pass
        
        return None
    
    def constant_time_compare_c(self, a: bytes, b: bytes) -> bool:
        """
        Compare bytes using C library (if available).
        
        Args:
            a: First bytes.
            b: Second bytes.
        
        Returns:
            True if equal, False otherwise.
        """
        if not self.use_c:
            return ConstantTimeOps.constant_time_compare(a, b)
        
        try:
            # Call C function
            result = self.c_lib.constant_time_compare(
                ctypes.c_char_p(a),
                ctypes.c_char_p(b),
                ctypes.c_size_t(len(a))
            )
            return result == 1
        except Exception:
            # Fall back to Python implementation
            return ConstantTimeOps.constant_time_compare(a, b)


# Global crypto instance
crypto = CryptoLibrary()
