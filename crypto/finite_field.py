"""
Finite field arithmetic over GF(p), where p is prime.

All field elements are represented as Python ints in the range [0, p-1].
The FiniteField class binds a modulus p and provides the operations.
"""

from __future__ import annotations
import secrets
from typing import Iterable


class FieldError(ValueError):
    """Raised when an operation is invalid in the field (e.g. inverse of 0)."""


def _is_probable_prime(n: int, k: int = 40) -> bool:
    """
    Miller-Rabin primality test.

    - Deterministic for n < 2^64 using a proven witness set.
    - Probabilistic for larger n using k random witnesses (error < 4^-k).
    """
    if type(n) is not int:
        raise TypeError("n must be an integer")
    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")

    if n < 2:
        return False

    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for sp in small_primes:
        if n == sp:
            return True
        if n % sp == 0:
            return False

    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1

    # Proven deterministic witness set for all unsigned 64-bit integers
    if n < 2**64:
        witnesses = [2, 325, 9375, 28178, 450775, 9780504, 1795265022]
        for a in witnesses:
            if a >= n:
                continue
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = (x * x) % n
                if x == n - 1:
                    break
            else:
                return False
        return True

    # Probabilistic Miller-Rabin for n >= 2^64
    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def is_prime(n: int) -> bool:
    """Public primality check."""
    return _is_probable_prime(n)


class FiniteField:
    """
    Arithmetic over GF(p) for a prime p.

    Elements are integers in [0, p-1]. Every operation returns an int in [0, p-1].
    """

    def __init__(self, p: int):
        if type(p) is not int:
            raise TypeError("p must be an int")
        if p < 2:
            raise ValueError("p must be >= 2")
        if not is_prime(p):
            raise ValueError(f"p = {p} is not prime")
        self.p = p

    # ---------- internal validation ----------

    @staticmethod
    def _check_int(*values: int) -> None:
        """Ensure all operands are strict integers (not booleans)."""
        if any(type(v) is not int for v in values):
            raise TypeError("field operands must be integers")

    # ---------- construction / validation ----------

    def __call__(self, value: int) -> int:
        """Reduce an arbitrary integer into the field."""
        self._check_int(value)
        return value % self.p

    def validate(self, value: int) -> int:
        """Ensure value is already a canonical field element."""
        self._check_int(value)
        if value < 0 or value >= self.p:
            raise FieldError(
                f"field element {value} not in [0, {self.p - 1}]"
            )
        return value

    # ---------- core arithmetic ----------

    def add(self, a: int, b: int) -> int:
        self._check_int(a, b)
        return (a + b) % self.p

    def sub(self, a: int, b: int) -> int:
        self._check_int(a, b)
        return (a - b) % self.p

    def mul(self, a: int, b: int) -> int:
        self._check_int(a, b)
        return (a * b) % self.p

    def neg(self, a: int) -> int:
        self._check_int(a)
        return (-a) % self.p

    def pow(self, base: int, exp: int) -> int:
        """Exponentiation in the field. exp may be any non-negative int."""
        self._check_int(base, exp)
        if exp < 0:
            raise ValueError("exp must be >= 0; use inv() for negative powers")
        return pow(base % self.p, exp, self.p)

    def inv(self, a: int) -> int:
        """
        Modular multiplicative inverse using Fermat's little theorem:
            a^(p-2) mod p == a^-1 mod p   (for prime p, a != 0)
        """
        self._check_int(a)
        a = a % self.p
        if a == 0:
            raise FieldError("0 has no multiplicative inverse")
        return pow(a, self.p - 2, self.p)

    # ---------- polynomial helpers ----------

    def poly_eval(self, coeffs: Iterable[int], x: int) -> int:
        """
        Evaluate polynomial with coefficients [c0, c1, ..., cn] at x.
        Uses Horner's method.
        """
        self._check_int(x)
        coeff_list = list(coeffs)
        for c in coeff_list:
            self._check_int(c)

        acc = 0
        for c in reversed(coeff_list):
            acc = (acc * x + c) % self.p
        return acc

    # ---------- equality / misc ----------

    def __eq__(self, other) -> bool:
        return isinstance(other, FiniteField) and other.p == self.p

    def __hash__(self) -> int:
        return hash(("FiniteField", self.p))

    def __repr__(self) -> str:
        return f"FiniteField(p={self.p})"