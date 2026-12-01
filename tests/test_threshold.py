import pytest
from threshold_kdc.shamir import split_secret
from threshold_kdc.reconstruct import reconstruct_secret

P = 2**127 - 1


def test_three_of_five_reconstructs_secret():
    secret = 123456789
    shares = split_secret(secret, 5, 3, P)
    assert reconstruct_secret([shares[0], shares[2], shares[4]], 3, P) == secret


def test_below_threshold_is_rejected():
    shares = split_secret(42, 5, 3, P)
    with pytest.raises(ValueError):
        reconstruct_secret(shares[:2], 3, P)


def test_duplicate_coordinates_are_rejected():
    with pytest.raises(ValueError):
        reconstruct_secret([(1, 3), (1, 4), (2, 5)], 3, P)


def test_invalid_threshold_configuration_is_rejected():
    with pytest.raises(ValueError):
        split_secret(42, 5, 6, P)
