import pytest
from crypto.key_encoding import bytes_to_int, int_to_bytes

# ---------- Basic Functionality ----------

def test_bytes_to_int():
    assert bytes_to_int(b'\x01\x02') == 258
    assert bytes_to_int(b'\x00') == 0

def test_int_to_bytes():
    assert int_to_bytes(258, length=2) == b'\x01\x02'
    assert int_to_bytes(0, length=2) == b'\x00\x00'

def test_round_trip():
    original_bytes = b'\xde\xad\xbe\xef' * 8  # 32 bytes
    as_int = bytes_to_int(original_bytes)
    back_to_bytes = int_to_bytes(as_int, length=32)
    assert back_to_bytes == original_bytes

# ---------- Edge Case & Security Validation ----------

def test_bytes_to_int_invalid_type():
    with pytest.raises(TypeError, match="Input must be bytes"):
        bytes_to_int("not bytes")

def test_int_to_bytes_invalid_type():
    with pytest.raises(TypeError, match="Value must be an integer"):
        int_to_bytes("123")
    with pytest.raises(TypeError, match="Value must be an integer"):
        int_to_bytes(1.5)
    with pytest.raises(TypeError, match="Value must be an integer"):
        int_to_bytes(True)  # Python bool is a subclass of int

def test_int_to_bytes_negative_value():
    with pytest.raises(ValueError, match="Value cannot be negative"):
        int_to_bytes(-5)

def test_int_to_bytes_invalid_length():
    with pytest.raises(TypeError, match="Length must be an integer"):
        int_to_bytes(123, length="32")
    with pytest.raises(ValueError, match="Length cannot be negative"):
        int_to_bytes(123, length=-1)

def test_int_to_bytes_overflow():
    # 258 requires 2 bytes. Asking for 1 byte should fail.
    with pytest.raises(ValueError, match="cannot fit into 1 bytes"):
        int_to_bytes(258, length=1)