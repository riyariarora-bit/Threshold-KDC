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
    Reconstructs the secret (the constant term of the polynomial) from
    a list of shares (x, y).
    """
    if not shares:
        raise ValueError("Cannot reconstruct from an empty list of shares")

    F = FiniteField(p)
    
    # Ensure all x-coordinates are unique
    x_coords = [x for x, y in shares]
    if len(set(x_coords)) != len(x_coords):
        raise ValueError("Duplicate x-coordinates found in shares")

    secret = 0

    for i, (xi, yi) in enumerate(shares):
        # Calculate the Lagrange basis coefficient L_i(0)
        # L_i(0) = product( (-xj) / (xi - xj) ) for all j != i
        
        numerator = 1
        denominator = 1
        
        for j, (xj, yj) in enumerate(shares):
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