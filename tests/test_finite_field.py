"""
Tests for crypto/finite_field.py.

Strategy:
- Use small primes with hand-computed vectors.
- Property-test core laws (commutativity, associativity, distributivity, inverses).
- Cross-check inv() against a brute-force inverse for tiny primes.
"""

import pytest

from crypto.finite_field import FiniteField, FieldError, is_prime


# ---------- primality ----------

@pytest.mark.parametrize("n", [2, 3, 5, 7, 11, 17, 97, 7919, 104729])
def test_is_prime_true(n):
    assert is_prime(n)


@pytest.mark.parametrize("n", [0, 1, 4, 6, 9, 15, 21, 100, 7917])
def test_is_prime_false(n):
    assert not is_prime(n)


# ---------- construction ----------

def test_requires_prime():
    with pytest.raises(ValueError):
        FiniteField(15)


def test_rejects_too_small():
    with pytest.raises(ValueError):
        FiniteField(1)


# ---------- basic arithmetic on GF(17) ----------

P = 17
F = FiniteField(P)


def test_add():
    assert F.add(10, 12) == 5    # 22 mod 17
    assert F.add(0, 0) == 0
    assert F.add(16, 16) == 15   # 32 mod 17


def test_sub():
    assert F.sub(3, 10) == 10    # -7 mod 17
    assert F.sub(0, 1) == 16


def test_mul():
    assert F.mul(10, 12) == 1    # 120 mod 17
    assert F.mul(0, 5) == 0


def test_neg():
    assert F.neg(0) == 0
    assert F.neg(1) == 16
    assert F.neg(16) == 1


def test_pow():
    assert F.pow(2, 4) == 16
    assert F.pow(2, 8) == 1      # 256 mod 17
    assert F.pow(3, 0) == 1
    with pytest.raises(ValueError):
        F.pow(2, -1)


# ---------- inverse ----------

def test_inv_small():
    # In GF(17): 2*9 = 18 ≡ 1, 3*6 = 18 ≡ 1, 5*7 = 35 ≡ 1
    assert F.inv(2) == 9
    assert F.inv(3) == 6
    assert F.inv(5) == 7
    assert F.inv(1) == 1


def test_inv_zero_raises():
    with pytest.raises(FieldError):
        F.inv(0)


@pytest.mark.parametrize("p", [7, 13, 17, 97, 65537])
def test_inv_property(p):
    Fp = FiniteField(p)
    for a in range(1, p):
        inv = Fp.inv(a)
        assert Fp.mul(a, inv) == 1, f"failed for a={a}, p={p}"


# ---------- field laws ----------

@pytest.mark.parametrize("p", [17, 97])
def test_field_laws(p):
    Fp = FiniteField(p)
    elems = range(0, min(p, 50))
    for a in elems:
        for b in elems:
            # commutativity
            assert Fp.add(a, b) == Fp.add(b, a)
            assert Fp.mul(a, b) == Fp.mul(b, a)
            # identity
            assert Fp.add(a, 0) == a
            assert Fp.mul(a, 1) == a % p
            # inverse law
            assert Fp.sub(a, b) == Fp.add(a, Fp.neg(b))
    # associativity and distributivity on a small triple sample
    for a in elems:
        for b in elems:
            for c in [0, 1, (a + b) % p]:
                assert Fp.add(Fp.add(a, b), c) == Fp.add(a, Fp.add(b, c))
                assert Fp.mul(Fp.mul(a, b), c) == Fp.mul(a, Fp.mul(b, c))
                assert Fp.mul(a, Fp.add(b, c)) == Fp.add(Fp.mul(a, b), Fp.mul(a, c))


# ---------- polynomial evaluation ----------

def test_poly_eval_constant():
    # f(x) = 5
    assert F.poly_eval([5], 3) == 5
    assert F.poly_eval([5], 0) == 5


def test_poly_eval_linear():
    # f(x) = 5 + 3x over GF(17)
    coeffs = [5, 3]
    assert F.poly_eval(coeffs, 0) == 5
    assert F.poly_eval(coeffs, 1) == 8
    assert F.poly_eval(coeffs, 2) == 11
    assert F.poly_eval(coeffs, 3) == 14


def test_poly_eval_quadratic():
    # f(x) = 5 + 3x + 2x^2 over GF(17)
    coeffs = [5, 3, 2]
    # f(2) = 5 + 6 + 8 = 19 ≡ 2
    assert F.poly_eval(coeffs, 2) == 2
    # f(3) = 5 + 9 + 18 = 32 ≡ 15
    assert F.poly_eval(coeffs, 3) == 15


# ---------- canonicalization / validation ----------

def test_call_reduces():
    assert F(20) == 3
    assert F(-1) == 16


def test_validate_rejects_out_of_range():
    with pytest.raises(FieldError):
        F.validate(17)
    with pytest.raises(FieldError):
        F.validate(-1)
    assert F.validate(16) == 16


# ---------- equality ----------

def test_field_equality():
    assert FiniteField(17) == FiniteField(17)
    assert FiniteField(17) != FiniteField(19)
def test_arithmetic_rejects_booleans():
    F = FiniteField(17)
    with pytest.raises(TypeError):
        F.add(True, 5)
    with pytest.raises(TypeError):
        F.mul(5, False)
    with pytest.raises(TypeError):
        F.neg(True)
    with pytest.raises(TypeError):
        F.pow(True, 3)
    with pytest.raises(TypeError):
        F.inv(True)

def test_arithmetic_rejects_floats():
    F = FiniteField(17)
    with pytest.raises(TypeError):
        F.add(1.5, 3)
    with pytest.raises(TypeError):
        F.mul(3, 2.0)

def test_poly_eval_rejects_invalid_coefficients():
    F = FiniteField(17)
    with pytest.raises(TypeError):
        F.poly_eval([5, True, 7], 2)
    with pytest.raises(TypeError):
        F.poly_eval([5, "three", 7], 2)
    with pytest.raises(TypeError):
        F.poly_eval([5, 3, 7], True)

def test_poly_eval_zero_polynomial():
    F = FiniteField(17)
    # An empty coefficient list is a valid zero polynomial
    assert F.poly_eval([], 5) == 0