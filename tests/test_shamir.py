"""
Tests for crypto/shamir.py.

Since we haven't built the reconstruction module (lagrange.py) yet, 
these tests verify the properties of the generated shares.
"""

import pytest
from crypto.shamir import split_secret
from crypto.finite_field import FiniteField

P = 17
F = FiniteField(P)

def test_split_invalid_parameters():
    with pytest.raises(ValueError, match="cannot be greater"):
        split_secret(5, 3, 5, P)  # t=5, n=3
    with pytest.raises(ValueError, match="at least 2"):
        split_secret(5, 5, 1, P)  # t=1
    with pytest.raises(ValueError, match="in the field"):
        split_secret(20, 5, 3, P) # secret > p

def test_split_returns_correct_number_of_shares():
    shares = split_secret(5, 5, 3, P)
    assert len(shares) == 5
    # Check x coordinates are 1, 2, 3, 4, 5
    assert [x for x, y in shares] == [1, 2, 3, 4, 5]

def test_all_y_values_are_in_field():
    shares = split_secret(5, 5, 3, P)
    for x, y in shares:
        assert 0 <= y < P

def test_shares_are_not_the_secret():
    # With a random polynomial, the shares (evaluated at x > 0) 
    # should almost never equal the secret (x = 0).
    secret = 5
    shares = split_secret(secret, 5, 3, P)
    for x, y in shares:
        assert y != secret

def test_mock_rng_gives_deterministic_shares():
    """
    If we mock the random number generator, we can predict the polynomial
    and verify the polynomial evaluation is exactly correct.
    """
    class MockRNG:
        def __init__(self, values):
            self.values = values
            self.index = 0
        def randbelow(self, p):
            val = self.values[self.index]
            self.index += 1
            return val

    # Let's force the polynomial: f(x) = 5 + 2x + 3x^2
    # We use t=3, so we need 2 random coefficients.
    mock_rng = MockRNG([2, 3])
    
    # f(1) = 5 + 2 + 3 = 10
    # f(2) = 5 + 4 + 12 = 21 = 4 mod 17
    # f(3) = 5 + 6 + 27 = 38 = 4 mod 17
    # f(4) = 5 + 8 + 48 = 61 = 10 mod 17
    # f(5) = 5 + 10 + 75 = 90 = 5 mod 17
    
    expected_shares = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
    
    shares = split_secret(5, 5, 3, P, rng=mock_rng)
    assert shares == expected_shares

def test_large_prime():
    """Test with a realistic 256-bit prime."""
    # A common safe prime used in cryptography
    large_p = 2**256 - 2**224 + 2**192 + 2**96 - 1
    secret = 12345678901234567890
    
    shares = split_secret(secret, 5, 3, large_p)
    assert len(shares) == 5
    for x, y in shares:
        assert 0 <= y < large_p