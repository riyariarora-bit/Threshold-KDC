"""
Lagrange Interpolation over GF(p).

Reconstructs a secret from `t` shares using the Lagrange basis polynomials.
The coefficients of the basis polynomials require modular inverses, which
we compute using the Extended Euclidean Algorithm.
"""

from __future__ import annotations
from typing import List, Tuple

from .finite_field import FiniteField
from .modular_inverse import modinv_eea

def reconstruct_secret(shares: List[Tuple[int, int]], p: int) -> int:
    """
    Reconstructs the secret (constant term) from shares
    using Lagrange interpolation over GF(p).
    """
    # 1. Modulus Validation
    if type(p) is not int:
        raise TypeError("Modulus must be an integer")
    if p <= 1:
        raise ValueError("Prime field modulus must be greater than 1")
        
    # 2. Initialize Finite Field immediately (fails fast if p is not prime)
    F = FiniteField(p)

    if not shares:
        raise ValueError("Cannot reconstruct from an empty list of shares")

    # 3. Share Coordinate Validation
    for x, y in shares:
        if type(x) is not int or type(y) is not int:
            raise TypeError("Share coordinates must be integers")
        if x == 0:
            raise ValueError("Share x-coordinate cannot be 0")
        if not (0 < x < p):
            raise ValueError("Share x-coordinate must be in GF(p)")
        if not (0 <= y < p):
            raise ValueError("Share y-coordinate must be in GF(p)")

    # 4. Duplicate Check
    x_coords = [x for x, y in shares]
    if len(set(x_coords)) != len(x_coords):
        raise ValueError("Duplicate x-coordinates found in shares")

    # 5. Lagrange Interpolation
    secret = 0

    for i, (xi, yi) in enumerate(shares):
        # Calculate the Lagrange basis coefficient L_i(0)
        # L_i(0) = product( (-xj) / (xi - xj) ) for all j != i
        
        numerator = 1
        denominator = 1
        
        for j, (xj, _) in enumerate(shares):
            if i == j:
                continue
            
            # Numerator: -xj mod p
            numerator = F.mul(numerator, F.neg(xj))
            
            # Denominator: (xi - xj) mod p
            denominator = F.mul(denominator, F.sub(xi, xj))

        # L_i(0) = numerator * (denominator)^-1 mod p
        denom_inv = modinv_eea(denominator, p)
        lagrange_coeff = F.mul(numerator, denom_inv)

        # Add yi * L_i(0) to the running total
        term = F.mul(yi, lagrange_coeff)
        secret = F.add(secret, term)

    return secret