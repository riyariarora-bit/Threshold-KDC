"""
Shamir Secret Sharing over GF(p).

Splits a secret into `n` shares such that any `t` shares can reconstruct it,
but `t-1` shares reveal absolutely nothing about the secret.
"""

from __future__ import annotations
import secrets
from typing import List, Tuple

from .finite_field import FiniteField

def split_secret(
    secret: int, 
    n: int, 
    t: int, 
    p: int, 
    rng = secrets
) -> List[Tuple[int, int]]:
    """
    Splits `secret` into `n` shares using a threshold of `t`.
    
    Returns a list of (x, y) tuples, where x is the share index (1 to n)
    and y is the evaluated share value in GF(p).
    """
    if t > n:
        raise ValueError("Threshold t cannot be greater than total shares n")
    if t < 2:
        raise ValueError("Threshold t must be at least 2")
    if secret < 0 or secret >= p:
        raise ValueError(f"Secret must be in the field [0, {p-1}]")
        
    F = FiniteField(p)

    # 1. Generate a random polynomial of degree t-1
    # f(x) = secret + a_1*x + a_2*x^2 + ... + a_{t-1}*x^{t-1}
    # The constant term is the secret itself.
    coeffs = [secret]
    for _ in range(t - 1):
        # Generate a random coefficient in GF(p)
        # Handle both `secrets` module and standard `random.Random`
        if hasattr(rng, 'randbelow'):
            a = rng.randbelow(p)
        else:
            a = rng.randrange(p)
        coeffs.append(a)

    # 2. Evaluate the polynomial at x = 1, 2, ..., n to create shares
    shares = []
    for x in range(1, n + 1):
        y = F.poly_eval(coeffs, x)
        shares.append((x, y))

    return shares