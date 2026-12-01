"""
Utilities to convert between byte-strings (real-world keys)
and integers (finite field elements).
"""

def bytes_to_int(data: bytes) -> int:
    """Convert bytes to a big-endian integer."""
    if not isinstance(data, bytes):
        raise TypeError("Input must be bytes")

    return int.from_bytes(data, byteorder="big")


def int_to_bytes(value: int, length: int = 32) -> bytes:
    """Convert an integer back to a fixed-length byte string."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("Value must be an integer")

    if value < 0:
        raise ValueError("Value cannot be negative")

    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("Length must be an integer")

    if length < 0:
        raise ValueError("Length cannot be negative")

    try:
        return value.to_bytes(length, byteorder="big")
    except OverflowError:
        raise ValueError(
            f"Value cannot fit into {length} bytes"
        ) from None