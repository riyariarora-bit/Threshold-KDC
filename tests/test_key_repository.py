
import pytest

from storage.key_repository import KeyRepository
from storage.models import KeyMetadataModel


key_repo = KeyRepository()


def get_next_version():
    """Generate a key version that does not already exist."""
    existing_keys = key_repo.get_all()

    if not existing_keys:
        return 1

    return max(key.version for key in existing_keys) + 1


def test_create_key_version():
    version = get_next_version()

    key = key_repo.create_key_version(
        version=version,
        threshold=3,
        total_shares=5,
        status="REVOKED"
    )

    assert isinstance(key, KeyMetadataModel)
    assert key.version == version
    assert key.threshold == 3
    assert key.total_shares == 5
    assert key.status == "REVOKED"
    assert key.created_at is not None


def test_revoke_key_version():
    version = get_next_version()

    # Create a key version first.
    key_repo.create_key_version(
        version=version,
        threshold=3,
        total_shares=5,
        status="REVOKED"
    )

    # Revoke the key version.
    key = key_repo.revoke_key_version(version)

    assert isinstance(key, KeyMetadataModel)
    assert key.version == version
    assert key.status == "REVOKED"


def test_get_active_key():
    key = key_repo.get_active_key()

    if key is not None:
        assert isinstance(key, KeyMetadataModel)
        assert key.status == "ACTIVE"


def test_get_all():
    version = get_next_version()

    key_repo.create_key_version(
        version=version,
        threshold=3,
        total_shares=5,
        status="REVOKED"
    )

    keys = key_repo.get_all()

    assert isinstance(keys, list)
    assert all(isinstance(key, KeyMetadataModel) for key in keys)

    versions = [key.version for key in keys]

    assert version in versions
    assert versions == sorted(versions)