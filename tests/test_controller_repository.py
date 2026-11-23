
import pytest
from postgrest.exceptions import APIError

from storage.controller_repository import ControllerRepository
from storage.models import ControllerModel


controller_repo = ControllerRepository()


def test_get_all_controllers():
    controllers = controller_repo.get_all()

    assert isinstance(controllers, list)
    assert all(isinstance(c, ControllerModel) for c in controllers)

    # Controller IDs should be in ascending order
    ids = [controller.id for controller in controllers]
    assert ids == sorted(ids)


def test_get_controller_by_id():
    controllers = controller_repo.get_all()

    if not controllers:
        pytest.skip("No controllers found in the database")

    controller_id = controllers[0].id
    controller = controller_repo.get_by_id(controller_id)

    assert isinstance(controller, ControllerModel)
    assert controller.id == controller_id


def test_get_nonexistent_controller():
    controller = controller_repo.get_by_id(999)

    assert controller is None


def test_update_controller_status():
    controllers = controller_repo.get_all()

    if not controllers:
        pytest.skip("No controllers found in the database")

    controller_id = controllers[0].id
    original_status = controllers[0].status

    new_status = "OFFLINE" if original_status == "ONLINE" else "ONLINE"

    try:
        updated = controller_repo.update_status(controller_id, new_status)

        assert isinstance(updated, ControllerModel)
        assert updated.id == controller_id
        assert updated.status == new_status

    finally:
        # Restore the original status so the test does not
        # leave the shared database in a modified state.
        controller_repo.update_status(controller_id, original_status)


def test_invalid_controller_status():
    with pytest.raises(ValueError):
        controller_repo.update_status(1, "BROKEN")


def test_duplicate_controller_creation():
    controllers = controller_repo.get_all()

    if not controllers:
        pytest.skip("No controllers found in the database")

    existing = controllers[0]

    with pytest.raises(APIError):
        controller_repo.create_controller(
            existing.id,
            existing.name,
            existing.status
        )
