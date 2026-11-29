"""
Tests for crypto/modular_inverse.py.

We cross-check the EEA-based inverse against two independent oracles:
1. The Fermat-based inverse built into FiniteField.
2. Python's built-in pow(a, -1, p) (available in Python 3.8+).
"""

import math
import random
import pytest

from crypto.modular_inverse import modinv_eea
from crypto.finite_field import FiniteField


# ---------- known-value tests ----------

def test_modinv_known_values():
    # In GF(17): 2*9 = 18 = 1 mod 17
    assert modinv_eea(2, 17) == 9
    assert modinv_eea(3, 17) == 6
    assert modinv_eea(5, 17) == 7


def test_modinv_one():
    assert modinv_eea(1, 17) == 1


# ---------- error handling ----------

def test_modinv_zero_raises():
    with pytest.raises(ValueError):
        modinv_eea(0, 17)


def test_modinv_no_inverse_raises():
    # gcd(6, 15) = 3, so 6 has no inverse mod 15
    with pytest.raises(ValueError):
        modinv_eea(6, 15)


# ---------- cross-check against oracles ----------

@pytest.mark.parametrize("p", [7, 13, 17, 97, 65537, 104729])
def test_modinv_against_fermat(p):
    """
    EEA inverse must match Fermat's little theorem inverse
    for every non-zero element in the field.
    """
    Fp = FiniteField(p)
    for a in range(1, p):
        eea_inv = modinv_eea(a, p)
        fermat_inv = Fp.inv(a)
        assert eea_inv == fermat_inv, f"Mismatch for a={a}, p={p}"


def test_modinv_against_python_builtin():
    """
    Cross-check against Python's built-in modular inverse (Python 3.8+).
    """
    rng = random.Random(42)
    for _ in range(100):
        p = rng.getrandbits(256) | 1  # Ensure odd
        a = rng.randint(1, p - 1)
        
        if math.gcd(a, p) != 1:
            continue
            
        eea_inv = modinv_eea(a, p)
        builtin_inv = pow(a, -1, p)
        assert eea_inv == builtin_inv, f"Mismatch for a={a}, p={p}"


def test_modinv_property():
    """Verify the defining property: a * a^-1 == 1 mod p."""
    rng = random.Random(999)
    for _ in range(100):
        p = rng.choice([17, 97, 65537])
        a = rng.randint(1, p - 1)
        inv = modinv_eea(a, p)
        assert (a * inv) % p == 1
def test_modinv_basic():
    assert modinv_eea(3, 11) == 4

def test_modinv_negative_number():
    # -3 ≡ 8 mod 11. 8 * 7 = 56 ≡ 1 mod 11
    assert modinv_eea(-3, 11) == 7

def test_modinv_large_prime():
    p = 2**127 - 1
    a = 123456789
    inverse = modinv_eea(a, p)
    assert (a * inverse) % p == 1

def test_modinv_non_invertible():
    with pytest.raises(ValueError, match="No modular inverse"):
        modinv_eea(6, 15)

def test_modinv_zero():
    with pytest.raises(ValueError):
        modinv_eea(0, 17)

def test_modinv_invalid_modulus():
    with pytest.raises(ValueError):
        modinv_eea(3, 1)

def test_modinv_boolean_input():
    with pytest.raises(TypeError):
        modinv_eea(True, 11)
    with pytest.raises(TypeError):
        modinv_eea(3, True)