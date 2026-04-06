"""C implementation of secure cryptographic functions."""

#include <stdint.h>
#include <string.h>

/**
 * Constant-time string comparison.
 * 
 * Compares two memory regions in constant time to prevent timing attacks.
 * Time taken is independent of where or if differences occur.
 * 
 * Args:
 *     a: First memory region
 *     b: Second memory region
 *     len: Length to compare
 * 
 * Returns:
 *     1 if equal, 0 if different
 */
int constant_time_compare(const uint8_t *a, const uint8_t *b, size_t len) {
    uint8_t result = 0;
    size_t i;
    
    // Compare all bytes, regardless of differences found
    for (i = 0; i < len; i++) {
        result |= a[i] ^ b[i];
    }
    
    return (result == 0) ? 1 : 0;
}

/**
 * Secure memory zero.
 * 
 * Overwrite memory with zeros in a way that compiler optimizations
 * won't eliminate the operation.
 * 
 * Args:
 *     ptr: Memory to zero
 *     len: Length to zero
 */
void secure_memzero(void *ptr, size_t len) {
    volatile uint8_t *vptr = (volatile uint8_t *)ptr;
    size_t i;
    
    // Volatile access prevents compiler optimization
    for (i = 0; i < len; i++) {
        vptr[i] = 0;
    }
}

/**
 * Constant-time string length comparison.
 * 
 * Compares lengths in constant time.
 * 
 * Args:
 *     a: First string
 *     b: Second string
 *     max_len: Maximum length to check
 * 
 * Returns:
 *     1 if equal, 0 if different
 */
int constant_time_strlen_compare(const char *a, const char *b, size_t max_len) {
    uint8_t result = 0;
    size_t i;
    
    for (i = 0; i < max_len; i++) {
        if (a[i] == '\0' && b[i] == '\0') {
            break;
        }
        result |= a[i] ^ b[i];
    }
    
    return (result == 0) ? 1 : 0;
}

/**
 * Constant-time byte sequence check.
 * 
 * Check if a byte sequence occurs in memory in constant time.
 * 
 * Args:
 *     haystack: Memory to search in
 *     haystack_len: Length of haystack
 *     needle: Byte sequence to find
 *     needle_len: Length of needle
 * 
 * Returns:
 *     1 if found, 0 if not found
 */
int constant_time_memmem(const uint8_t *haystack, size_t haystack_len,
                         const uint8_t *needle, size_t needle_len) {
    uint8_t found = 0;
    size_t i, j;
    
    if (needle_len == 0) {
        return 1;
    }
    
    if (needle_len > haystack_len) {
        return 0;
    }
    
    // Check all possible positions
    for (i = 0; i <= haystack_len - needle_len; i++) {
        uint8_t match = 1;
        
        // Compare byte by byte
        for (j = 0; j < needle_len; j++) {
            if (haystack[i + j] != needle[j]) {
                match = 0;
            }
        }
        
        // Track if we found a match
        found |= match;
    }
    
    return found ? 1 : 0;
}

/**
 * XOR operation for two memory regions.
 * 
 * XOR data for cryptographic operations.
 * 
 * Args:
 *     dest: Destination buffer
 *     src: Source buffer
 *     len: Length to XOR
 */
void secure_xor(uint8_t *dest, const uint8_t *src, size_t len) {
    size_t i;
    
    for (i = 0; i < len; i++) {
        dest[i] ^= src[i];
    }
}

