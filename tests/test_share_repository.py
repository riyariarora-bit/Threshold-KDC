
import pytest
from uuid import uuid4
from postgrest.exceptions import APIError

from storage.database import get_supabase
from storage.share_repository import ShareRepository
from storage.models import ShareAssignmentModel
from storage.key_repository import KeyRepository
from storage.controller_repository import ControllerRepository
supabase = get_supabase()
share_repo = ShareRepository()
key_repo = KeyRepository()
controller_repo = ControllerRepository()

def create_test_controller(controller_id):
    """Create a controller if it does not already exist."""

    existing = controller_repo.get_by_id(controller_id)

    if existing is None:
        controller_repo.create_controller(
            controller_id=controller_id,
            name=f"Test-Controller-{controller_id}",
            status="ONLINE"
        )

def create_test_key():
    """Create a unique key version for testing."""
    existing_keys = key_repo.get_all()

    version = max(
        (key.version for key in existing_keys),
        default=0
    ) + 1

    key_repo.create_key_version(
        version=version,
        threshold=3,
        total_shares=5,
        status="REVOKED"
    )

    return version


def test_record_assignment():
    version = create_test_key()

    assignment = share_repo.record_assignment(
        key_version=version,
        controller_id=1,
        integrity_hash=f"hash_{uuid4().hex}"
    )

    assert isinstance(assignment, ShareAssignmentModel)
    assert assignment.key_version == version
    assert assignment.controller_id == 1
    assert assignment.integrity_hash.startswith("hash_")
    assert assignment.id is not None
    assert assignment.assigned_at is not None

def test_get_assignments_for_key():
    version = create_test_key()

    # Ensure both controllers exist before assigning shares
    create_test_controller(1)
    create_test_controller(2)

    share_repo.record_assignment(
        version, 1, f"hash_{uuid4().hex}"
    )
    share_repo.record_assignment(
        version, 2, f"hash_{uuid4().hex}"
    )

    assignments = share_repo.get_assignments_for_key(version)

    assert len(assignments) == 2
    assert all(
        assignment.key_version == version
        for assignment in assignments
    )


def test_get_assignments_for_controller():
    version1 = create_test_key()
    version2 = create_test_key()

    share_repo.record_assignment(
        version1, 1, f"hash_{uuid4().hex}"
    )
    share_repo.record_assignment(
        version2, 1, f"hash_{uuid4().hex}"
    )

    assignments = share_repo.get_assignments_for_controller(1)

    assert len(assignments) >= 2
    assert all(
        assignment.controller_id == 1
        for assignment in assignments
    )


def test_duplicate_assignment_rejected():
    version = create_test_key()

    share_repo.record_assignment(
        version, 1, f"hash_{uuid4().hex}"
    )

    with pytest.raises(APIError):
        share_repo.record_assignment(
            version, 1, f"hash_{uuid4().hex}"
        )
