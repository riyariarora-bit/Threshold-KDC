"""Shamir Secret Sharing: split one integer secret into threshold shares."""
import secrets
from .field import PrimeField


def split_secret(secret: int, total: int, threshold: int, prime: int):
    if type(secret) is not int or not 0 <= secret < prime:
        raise ValueError("Secret must be an integer in the field")
    if type(total) is not int or type(threshold) is not int:
        raise TypeError("Share counts must be integers")
    if not 2 <= threshold <= total < prime:
        raise ValueError("Require 2 <= threshold <= total < prime")
    field = PrimeField(prime)
    coefficients = [secret] + [secrets.randbelow(prime) for _ in range(threshold - 1)]
    shares = []
    for x in range(1, total + 1):
        y = 0
        for coefficient in reversed(coefficients):
            y = field.add(field.mul(y, x), coefficient)
        shares.append((x, y))
    return shares
