import pytest
from unittest.mock import Mock
import config
from crypto.shamir import split_secret
from crypto.finite_field import FiniteField

P = 17
F = FiniteField(P)

# --- Existing validations ---
def test_invalid_field_modulus():
    with pytest.raises(ValueError, match="must be greater than 1"):
        split_secret(5, 5, 3, 1)

def test_zero_shares():
    with pytest.raises(ValueError, match="at least 1"):
        split_secret(5, 0, 3, P)

def test_shares_exceed_modulus():
    with pytest.raises(ValueError, match="must be less than p"):
        split_secret(5, 17, 3, 17)

def test_negative_secret():
    with pytest.raises(ValueError, match="in the field"):
        split_secret(-1, 5, 3, P)

# --- New recommended tests ---
def test_zero_secret():
    # The secret 0 must be valid
    shares = split_secret(0, 5, 3, P)
    assert len(shares) == 5

def test_threshold_equals_total_shares():
    # e.g., a 3-of-3 scheme
    shares = split_secret(5, 3, 3, P)
    assert len(shares) == 3

def test_mock_rng_interface():
    # Ensure the mock works for both styles
    class MockRNG:
        def randbelow(self, p): return 2
        
    class MockRandRange:
        def randrange(self, p): return 3

    shares_1 = split_secret(5, 3, 3, P, rng=MockRNG())
    shares_2 = split_secret(5, 3, 3, P, rng=MockRandRange())
    
    assert len(shares_1) == 3
    assert len(shares_2) == 3