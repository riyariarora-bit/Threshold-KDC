import pytest
import itertools
from crypto.shamir import split_secret
from crypto.lagrange import reconstruct_secret

P = 17
LARGE_P = 2**127 - 1

# ==========================================
# 1. Functional / Reconstruction Tests
# ==========================================

def test_reconstruct_known_vector():
    shares = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
    assert reconstruct_secret([shares[0], shares[1], shares[2]], P) == 5
    assert reconstruct_secret([shares[1], shares[2], shares[3]], P) == 5

def test_reconstruct_with_more_than_threshold():
    shares = [(1, 10), (2, 4), (3, 4), (4, 10), (5, 5)]
    assert reconstruct_secret(shares, P) == 5

def test_all_combinations_reconstruct():
    """Proves that all 10 combinations of a 3-of-5 scheme work."""
    secret = 12345
    shares = split_secret(secret, 5, 3, LARGE_P)
    
    combinations = list(itertools.combinations(shares, 3))
    assert len(combinations) == 10
    
    for combo in combinations:
        reconstructed = reconstruct_secret(list(combo), LARGE_P)
        assert reconstructed == secret

# ==========================================
# 2. Input Validation Tests (Errors)
# ==========================================

def test_duplicate_shares_raise_error():
    shares = [(1, 10), (1, 10), (2, 4)]
    with pytest.raises(ValueError, match="Duplicate x-coordinates"):
        reconstruct_secret(shares, P)

def test_empty_shares_raise_error():
    with pytest.raises(ValueError, match="empty list"):
        reconstruct_secret([], P)

def test_invalid_modulus():
    with pytest.raises(ValueError, match="greater than 1"):
        reconstruct_secret([(1, 10)], 1)

def test_composite_modulus():
    """FiniteField should reject a known composite number like 15."""
    with pytest.raises(ValueError):
        reconstruct_secret([(1, 10)], 15)

def test_non_integer_modulus():
    with pytest.raises(TypeError, match="Modulus must be an integer"):
        reconstruct_secret([(1, 10)], 17.5)

def test_boolean_modulus():
    # Python's bool is a subclass of int, but type(p) is int catches it.
    with pytest.raises(TypeError):
        reconstruct_secret([(1, 10)], True)

def test_non_integer_coordinates():
    with pytest.raises(TypeError, match="coordinates must be integers"):
        reconstruct_secret([(1, 10), (2, 7.5)], P)

# ==========================================
# 3. Field Boundary Tests
# ==========================================

def test_zero_x_coordinate():
    with pytest.raises(ValueError, match="cannot be 0"):
        reconstruct_secret([(0, 10)], P)

def test_negative_x_coordinate():
    with pytest.raises(ValueError, match="must be in GF"):
        reconstruct_secret([(-1, 10)], P)

def test_x_coordinate_exceeds_modulus():
    with pytest.raises(ValueError, match="must be in GF"):
        reconstruct_secret([(17, 10)], P)

def test_negative_y_coordinate():
    with pytest.raises(ValueError, match="must be in GF"):
        reconstruct_secret([(1, -5)], P)

def test_y_coordinate_exceeds_modulus():
    with pytest.raises(ValueError, match="must be in GF"):
        reconstruct_secret([(1, 17)], P)

def test_boolean_coordinates():
    with pytest.raises(TypeError, match="must be integers"):
        reconstruct_secret([(True, 10)], P)