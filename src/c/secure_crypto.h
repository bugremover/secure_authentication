"""Header file for C cryptographic functions."""

#ifndef SECURE_CRYPTO_H
#define SECURE_CRYPTO_H

#include <stdint.h>
#include <stddef.h>

/**
 * Constant-time memory comparison.
 * 
 * @param a First memory region
 * @param b Second memory region  
 * @param len Length to compare
 * @return 1 if equal, 0 if different
 */
int constant_time_compare(const uint8_t *a, const uint8_t *b, size_t len);

/**
 * Secure memory zeroization.
 * 
 * @param ptr Memory to zero
 * @param len Length to zero
 */
void secure_memzero(void *ptr, size_t len);

/**
 * Constant-time string length comparison.
 * 
 * @param a First string
 * @param b Second string
 * @param max_len Maximum length to check
 * @return 1 if equal, 0 if different
 */
int constant_time_strlen_compare(const char *a, const char *b, size_t max_len);

/**
 * Constant-time byte sequence search.
 * 
 * @param haystack Memory to search
 * @param haystack_len Length of haystack
 * @param needle Sequence to find
 * @param needle_len Length of needle
 * @return 1 if found, 0 if not found
 */
int constant_time_memmem(const uint8_t *haystack, size_t haystack_len,
                         const uint8_t *needle, size_t needle_len);

/**
 * XOR operation for memory regions.
 * 
 * @param dest Destination buffer
 * @param src Source buffer
 * @param len Length to XOR
 */
void secure_xor(uint8_t *dest, const uint8_t *src, size_t len);

#endif // SECURE_CRYPTO_H

