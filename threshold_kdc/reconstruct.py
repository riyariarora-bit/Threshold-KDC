"""Recover a Shamir secret using Lagrange interpolation at x = 0."""
from .field import PrimeField


def reconstruct_secret(shares, threshold: int, prime: int) -> int:
    field = PrimeField(prime)
    if len(shares) < threshold:
        raise ValueError(f"Need at least {threshold} shares; received {len(shares)}")
    selected = shares[:threshold]
    xs = [x for x, _ in selected]
    if len(set(xs)) != len(xs):
        raise ValueError("Share x-coordinates must be unique")
    if any(type(x) is not int or type(y) is not int or not (1 <= x < prime and 0 <= y < prime) for x, y in selected):
        raise ValueError("Each share must contain field coordinates")
    secret = 0
    for i, (xi, yi) in enumerate(selected):
        numerator, denominator = 1, 1
        for j, (xj, _) in enumerate(selected):
            if i != j:
                numerator = field.mul(numerator, -xj)
                denominator = field.mul(denominator, xi - xj)
        basis = field.mul(numerator, field.inverse(denominator))
        secret = field.add(secret, field.mul(yi, basis))
    return secret
