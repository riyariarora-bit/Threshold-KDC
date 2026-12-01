"""
Extended Euclidean Algorithm (EEA).

For any two integers a, b, computes (g, x, y) such that:

    a*x + b*y == g == gcd(a, b)

The algorithm is iterative to avoid recursion-depth limits
when processing large integers used in cryptographic operations.
"""

from __future__ import annotations


def eea(a: int, b: int) -> tuple[int, int, int]:
    """
    Extended Euclidean Algorithm.

    Returns (g, x, y) such that a*x + b*y == g == gcd(a, b).

    Sign handling:
        gcd is always returned non-negative.
        If a = b = 0, returns (0, 0, 0).
        Otherwise the returned (x, y) satisfy the identity exactly.

    Examples:
        >>> eea(240, 46)
        (2, -9, 47)           # 240*(-9) + 46*47 == 2
        >>> eea(17, 5)
        (1, -2, 7)            # 17*(-2) + 5*7 == 1
    """
    # Strict type check: reject booleans which are subclass of int
    if type(a) is not int or type(b) is not int:
        raise TypeError("eea requires two integers")

    # Explicitly handle the (0, 0) edge case
    if a == 0 and b == 0:
        return 0, 0, 0

    # Track sign so gcd is non-negative, then flip coefficients at the end.
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t

    # old_r is the gcd; fix its sign (Python's // truncates toward -inf,
    # which can leave old_r negative for negative inputs).
    if old_r < 0:
        old_r = -old_r
        old_s = -old_s
        old_t = -old_t

    return old_r, old_s, old_t


def gcd(a: int, b: int) -> int:
    """Convenience wrapper: gcd(a, b) via EEA."""
    return eea(a, b)[0]