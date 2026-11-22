"""
Tests for crypto/lagrange.py.

This file contains the "Round-Trip" tests:
Split a secret -> take a subset of shares -> reconstruct -> verify it matches.
"""

import pytest
import random

from crypto.shamir import split_secret
from crypto.lagrange import reconstruct_secret

# A small prime for manual testing
P = 17

# A larger prime for realistic testing
LARGE_P = 2**127 - 1

def test_reconstruct_known_vector():
    # Shares from the exact Shamir test: f(x) = 5 + 2x + 3x^2 mod 17
    # The secret is the constant term, which is 5.
    shares = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
    
    # Test a few 3-share combinations (t=3)
    assert reconstruct_secret([shares[0], shares[1], shares[2]], P) == 5
    assert reconstruct_secret([shares[1], shares[2], shares[3]], P) == 5
    assert reconstruct_secret([shares[0], shares[2], shares[4]], P) == 5

def test_reconstruct_with_more_than_threshold():
    shares = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
    assert reconstruct_secret(shares, P) == 5

def test_duplicate_shares_raise_error():
    shares = [(1, 10), (1, 10), (2, 4)]
    with pytest.raises(ValueError, match="Duplicate x-coordinates"):
        reconstruct_secret(shares, P)

def test_empty_shares_raise_error():
    with pytest.raises(ValueError, match="empty list"):
        reconstruct_secret([], P)

def test_round_trip_small():
    """Split and reconstruct for every possible secret in GF(17)."""
    for secret in range(P):
        shares = split_secret(secret, 5, 3, P)
        
        # Try reconstructing from all 10 possible combinations of 3 shares
        for i in range(5):
            for j in range(i + 1, 5):
                for k in range(j + 1, 5):
                    subset = [shares[i], shares[j], shares[k]]
                    assert reconstruct_secret(subset, P) == secret

def test_round_trip_large_random():
    """Split and reconstruct a large secret using a large prime."""
    rng = random.Random(42)
    
    for _ in range(10):
        secret = rng.randint(0, LARGE_P - 1)
        shares = split_secret(secret, 5, 3, LARGE_P, rng=rng)
        
        # Shuffle and take exactly 3 shares
        rng.shuffle(shares)
        subset = shares[:3]
        
        reconstructed = reconstruct_secret(subset, LARGE_P)
        assert reconstructed == secret