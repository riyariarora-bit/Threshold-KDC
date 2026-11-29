"""
Tests for crypto/extended_euclidean.py.

Three layers of testing:
1. Known-value tests (hand-computed vectors).
2. The Bézout identity: a*x + b*y == gcd(a, b) — must hold for ALL inputs.
3. Cross-check gcd(a, b) against math.gcd (stdlib) — an independent oracle.
"""

import math
import random

import pytest

from crypto.extended_euclidean import eea, gcd


# ---------- known-value tests ----------

def test_eea_known_240_46():
    g, x, y = eea(240, 46)
    assert g == 2
    assert 240 * x + 46 * y == 2


def test_eea_known_17_5():
    g, x, y = eea(17, 5)
    assert g == 1
    assert 17 * x + 5 * y == 1


def test_eea_known_99_78():
    g, x, y = eea(99, 78)
    assert g == 3
    assert 99 * x + 78 * y == 3


def test_eea_coprime():
    g, x, y = eea(35, 15)
    assert g == 5
    assert 35 * x + 15 * y == 5


# ---------- edge cases ----------

def test_eea_zero_zero():
    assert eea(0, 0) == (0, 0, 0)


def test_eea_a_zero():
    g, x, y = eea(0, 7)
    assert g == 7
    assert 0 * x + 7 * y == 7


def test_eea_b_zero():
    g, x, y = eea(7, 0)
    assert g == 7
    assert 7 * x + 0 * y == 7


def test_eea_same():
    g, x, y = eea(13, 13)
    assert g == 13
    assert 13 * x + 13 * y == 13


# ---------- signs ----------

def test_eea_negative_a():
    g, x, y = eea(-240, 46)
    assert g == 2
    assert -240 * x + 46 * y == 2


def test_eea_negative_b():
    g, x, y = eea(240, -46)
    assert g == 2
    assert 240 * x + -46 * y == 2


def test_eea_both_negative():
    g, x, y = eea(-240, -46)
    assert g == 2
    assert -240 * x + -46 * y == 2


# ---------- property tests (the important ones) ----------

def test_bezout_identity_small_exhaustive():
    """For every pair in [-50, 50], the Bézout identity must hold."""
    for a in range(-50, 51):
        for b in range(-50, 51):
            g, x, y = eea(a, b)
            assert a * x + b * y == g, f"failed for ({a}, {b})"
            assert g >= 0


def test_gcd_matches_stdlib_random():
    """gcd via EEA must match math.gcd on random inputs."""
    rng = random.Random(12345)
    for _ in range(500):
        a = rng.randint(-10**12, 10**12)
        b = rng.randint(-10**12, 10**12)
        assert gcd(a, b) == math.gcd(a, b), f"mismatch for ({a}, {b})"


def test_bezout_identity_random_large():
    """Bézout must hold on large random pairs (incl. 256-bit-ish)."""
    rng = random.Random(67890)
    for _ in range(200):
        a = rng.randint(1, 2**256)
        b = rng.randint(1, 2**256)
        g, x, y = eea(a, b)
        assert a * x + b * y == g
        assert g == math.gcd(a, b)


def test_eea_coprime_corollary():
    """
    If gcd(a, b) == 1, then x is a multiplicative inverse of a mod b,
    and y is a multiplicative inverse of b mod a. This is the property
    modular_inverse.py will exploit.
    """
    rng = random.Random(24680)
    for _ in range(200):
        b = rng.randint(2, 10**9)
        a = rng.randint(1, b - 1)
        if math.gcd(a, b) != 1:
            continue
        g, x, y = eea(a, b)
        assert g == 1
        assert (a * x) % b == 1
        assert (b * y) % a == 1


# ---------- type errors ----------

def test_eea_rejects_non_int():
    with pytest.raises(TypeError):
        eea(1.5, 3)
    with pytest.raises(TypeError):
        eea(3, "4")

def test_eea_basic():
    g, x, y = eea(240, 46)
    assert g == 2
    assert 240 * x + 46 * y == g

def test_eea_negative_inputs():
    g, x, y = eea(-17, 5)
    assert g == 1
    assert -17 * x + 5 * y == g

def test_eea_zero_input():
    assert eea(17, 0) == (17, 1, 0)

def test_eea_both_zero():
    assert eea(0, 0) == (0, 0, 0)

def test_eea_boolean_input():
    with pytest.raises(TypeError):
        eea(True, 5)
    with pytest.raises(TypeError):
        eea(5, False)