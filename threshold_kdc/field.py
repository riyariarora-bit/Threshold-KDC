"""Small, dependency-free arithmetic helpers for a prime field GF(p)."""


def is_prime(n: int) -> bool:
    """Miller-Rabin primality check (deterministic below 2**64)."""
    if type(n) is not int or n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small:
        if n == prime:
            return True
        if n % prime == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022) if n < 2**64 else small
    for a in bases:
        a %= n
        if a in (0, 1):
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


class PrimeField:
    def __init__(self, modulus: int):
        if not is_prime(modulus):
            raise ValueError("The field modulus must be a prime integer >= 2")
        self.p = modulus

    def add(self, a: int, b: int) -> int:
        return (a + b) % self.p

    def sub(self, a: int, b: int) -> int:
        return (a - b) % self.p

    def mul(self, a: int, b: int) -> int:
        return (a * b) % self.p

    def inverse(self, value: int) -> int:
        value %= self.p
        if value == 0:
            raise ZeroDivisionError("Zero has no multiplicative inverse")
        old_r, r = self.p, value
        old_s, s = 0, 1
        while r:
            q = old_r // r
            old_r, r = r, old_r - q * r
            old_s, s = s, old_s - q * s
        if old_r != 1:
            raise ZeroDivisionError("Value has no inverse in this field")
        return old_s % self.p
