"""
Shamir Secret Sharing over GF(p).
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
    """
    # --- 1. Primitive Validations ---
    if p <= 1:
        raise ValueError("Prime field modulus p must be greater than 1")
    if n < 1:
        raise ValueError("Total shares n must be at least 1")
    if t < 2:
        raise ValueError("Threshold t must be at least 2")

    # --- 2. Relational Validations ---
    if t > n:
        raise ValueError("Threshold t cannot be greater than total shares n")
    if n >= p:
        raise ValueError("Total shares n must be less than p")
    if secret < 0 or secret >= p:
        raise ValueError(f"Secret must be in the field [0, {p-1}]")
        
    F = FiniteField(p)

    # 3. Generate a random polynomial of degree at most t-1
    # Every coefficient must be uniformly random to guarantee perfect secrecy.
    coeffs = [secret]
    for _ in range(t - 1):
        if hasattr(rng, "randbelow"):
            a = rng.randbelow(p)
        else:
            a = rng.randrange(p)
        coeffs.append(a)

    # 4. Evaluate the polynomial at x = 1, 2, ..., n to create shares
    shares = []
    for x in range(1, n + 1):
        y = F.poly_eval(coeffs, x)
        shares.append((x, y))

    return shares