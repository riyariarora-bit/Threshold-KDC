"""Generates the KDC Master Key."""

import secrets
from dataclasses import dataclass
from crypto.key_encoding import bytes_to_int
from config import PRIME_P

AES_KEY_LENGTH = 32

@dataclass
class MasterKey:
    raw_bytes: bytes
    as_int: int

def generate_master_key() -> MasterKey:
    """
    Generates a cryptographically secure 256-bit AES key.
    """
    raw = secrets.token_bytes(AES_KEY_LENGTH)
    as_int = bytes_to_int(raw)
    
    if as_int >= PRIME_P:
        raise ValueError("Generated key exceeds the finite field")
        
    return MasterKey(
        raw_bytes=raw,
        as_int=as_int
    )