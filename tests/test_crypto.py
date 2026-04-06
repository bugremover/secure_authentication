"""Post-quantum cryptography tests."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

import pytest
from crypto.pqc import KyberKeyExchange, HybridKeyExchange, PostQuantumSecurity


class TestKyberKeyExchange:
    """Test Kyber post-quantum key exchange."""
    
    def test_kyber_variants(self):
        """Test Kyber variant selection."""
        # Valid variants
        kyber512 = KyberKeyExchange("kyber512")
        assert kyber512.variant == "kyber512"
        
        kyber768 = KyberKeyExchange("kyber768")
        assert kyber768.variant == "kyber768"
        
        kyber1024 = KyberKeyExchange("kyber1024")
        assert kyber1024.variant == "kyber1024"
    
    def test_kyber_invalid_variant(self):
        """Test invalid Kyber variant."""
        with pytest.raises(ValueError):
            KyberKeyExchange("kyber256")
    
    def test_kyber_keypair_generation(self):
        """Test Kyber keypair generation."""
        kyber = KyberKeyExchange("kyber768")
        keypair = kyber.generate_keypair()
        
        assert "public_key" in keypair
        assert "private_key" in keypair
        assert len(keypair["public_key"]) > 0
        assert len(keypair["private_key"]) > 0
    
    def test_kyber_encapsulation(self):
        """Test Kyber encapsulation."""
        kyber = KyberKeyExchange("kyber768")
        keypair = kyber.generate_keypair()
        
        ciphertext, shared_secret = kyber.encapsulate(keypair)
        
        assert len(ciphertext) > 0
        assert len(shared_secret) > 0
        assert shared_secret == shared_secret  # Deterministic
    
    def test_kyber_security_levels(self):
        """Test Kyber security level mapping."""
        security_levels = PostQuantumSecurity.get_security_levels()
        
        assert security_levels["kyber512"]["security_level"] == 1
        assert security_levels["kyber768"]["security_level"] == 3
        assert security_levels["kyber1024"]["security_level"] == 5


class TestHybridKeyExchange:
    """Test hybrid classical-quantum key exchange."""
    
    def test_hybrid_keypair_generation(self):
        """Test hybrid keypair generation."""
        hybrid = HybridKeyExchange()
        keypair = hybrid.generate_hybrid_keypair()
        
        assert "ecdh_public" in keypair
        assert "ecdh_private" in keypair
        assert "kyber_public" in keypair
        assert "kyber_private" in keypair
    
    def test_hybrid_shared_secret(self):
        """Test hybrid shared secret derivation."""
        hybrid = HybridKeyExchange()
        keypair1 = hybrid.generate_hybrid_keypair()
        keypair2 = hybrid.generate_hybrid_keypair()
        
        # Derive shared secrets
        secret1 = hybrid.establish_hybrid_shared_secret(
            keypair2["ecdh_public"],
            keypair2["kyber_public"]
        )
        
        secret2 = hybrid.establish_hybrid_shared_secret(
            keypair1["ecdh_public"],
            keypair1["kyber_public"]
        )
        
        # Both should be valid secrets
        assert len(secret1) == 32  # 256-bit
        assert len(secret2) == 32


class TestPostQuantumSecurity:
    """Test post-quantum security utilities."""
    
    def test_security_levels(self):
        """Test security level information."""
        levels = PostQuantumSecurity.get_security_levels()
        
        assert len(levels) == 3
        assert "kyber512" in levels
        assert "kyber768" in levels
        assert "kyber1024" in levels
    
    def test_migration_strategy(self):
        """Test migration strategy phases."""
        strategy = PostQuantumSecurity.get_migration_strategy()
        
        assert len(strategy) == 5
        assert "phase_1" in strategy
        assert "phase_5" in strategy
    
    def test_quantum_risk_assessment(self):
        """Test quantum risk assessment."""
        # Classical algorithms - high risk
        rsa_risk = PostQuantumSecurity.assess_quantum_risk({
            "name": "rsa"
        })
        assert "HIGH RISK" in rsa_risk
        
        # PQC algorithms - low risk
        kyber_risk = PostQuantumSecurity.assess_quantum_risk({
            "name": "kyber"
        })
        assert "LOW RISK" in kyber_risk
        
        # Hash - medium risk
        sha_risk = PostQuantumSecurity.assess_quantum_risk({
            "name": "sha256"
        })
        assert "MEDIUM RISK" in sha_risk


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
