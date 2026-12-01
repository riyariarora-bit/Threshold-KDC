import pytest
from kdc.key_generator import generate_master_key, MasterKey, AES_KEY_LENGTH
from config import PRIME_P

def test_generate_master_key_default_size():
    key = generate_master_key()
    
    # Check it is the correct dataclass
    assert isinstance(key, MasterKey)
    
    # Check length is exactly 32 bytes (256 bits)
    assert len(key.raw_bytes) == AES_KEY_LENGTH == 32
    assert isinstance(key.as_int, int)
    
    # Check that the int representation matches the bytes
    assert key.as_int == int.from_bytes(key.raw_bytes, byteorder="big")

def test_generate_master_key_within_field():
    # Since our prime is 521 bits, a 256-bit key will always be < PRIME_P
    key = generate_master_key()
    assert key.as_int < PRIME_P

def test_generate_master_key_uniqueness():
    # Ensure that generating two keys yields different results
    key1 = generate_master_key()
    key2 = generate_master_key()
    
    assert key1.raw_bytes != key2.raw_bytes
    assert key1.as_int != key2.as_int