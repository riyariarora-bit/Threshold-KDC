"""Independent educational Threshold KDC implementation."""
from .shamir import split_secret
from .reconstruct import reconstruct_secret

__all__ = ["split_secret", "reconstruct_secret"]
