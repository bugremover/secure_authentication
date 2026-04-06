"""Makefile for building C cryptographic library."""

# Compiler settings
CC = gcc
CFLAGS = -Wall -Wextra -fPIC -O2 -fStack-protector-strong
LDFLAGS = -shared

# Platform detection
UNAME_S := $(shell uname -s)
UNAME_M := $(shell uname -m)

ifeq ($(UNAME_S),Linux)
    SO_EXT = .so
    CFLAGS += -D_GNU_SOURCE
endif
ifeq ($(UNAME_S),Darwin)
    SO_EXT = .dylib
    LDFLAGS = -dylib
endif
ifeq (OS,Windows_NT)
    SO_EXT = .dll
    CFLAGS += -D_WIN32
endif

# Default target
all: build

# Build library
build: secure_crypto.o
	$(CC) $(LDFLAGS) -o libsecure_crypto$(SO_EXT) $^
	@echo "Built libsecure_crypto$(SO_EXT)"

# Compile object files
secure_crypto.o: secure_crypto.c secure_crypto.h
	$(CC) $(CFLAGS) -c $<

# Run tests
test: build test_crypto.c
	$(CC) $(CFLAGS) -o test_crypto test_crypto.c -L. -Wl,-rpath,. -lsecure_crypto
	./test_crypto

# Clean
clean:
	rm -f *.o *.so *.dylib *.dll test_crypto
	@echo "Cleaned build artifacts"

# Install
install: build
	cp libsecure_crypto$(SO_EXT) /usr/local/lib/
	cp secure_crypto.h /usr/local/include/
	@echo "Installed libsecure_crypto"

.PHONY: all build test clean install
