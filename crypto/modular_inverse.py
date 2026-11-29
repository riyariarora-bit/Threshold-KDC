"""
Modular multiplicative inverse using the Extended Euclidean Algorithm.

Computes the inverse of a modulo p when gcd(a, p) = 1.
"""

from __future__ import annotations

from .extended_euclidean import eea


def modinv_eea(a: int, p: int) -> int:
    """
    Compute the modular multiplicative inverse of a modulo p using EEA.

    Returns x such that (a * x) % p == 1.
    Raises ValueError if the inverse does not exist (i.e., gcd(a, p) != 1).
    """
    # Strict type check: reject booleans which are a subclass of int
    if type(a) is not int or type(p) is not int:
        raise TypeError("modinv_eea requires two integers")
    
    if p <= 1:
        raise ValueError("modulus p must be >= 2")

    # EEA gives us (g, x, y) such that a*x + p*y = g
    g, x, _ = eea(a, p)
    
    if g != 1:
        raise ValueError(f"No modular inverse exists: gcd({a}, {p}) = {g}")
        
    # x might be negative; normalize to [0, p-1]
    return x % p