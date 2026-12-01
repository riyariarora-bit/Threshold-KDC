import pytest
from threshold_kdc.manager import KDCManager


def make_manager():
    manager = KDCManager(total_controllers=5, threshold=3)
    for number in range(1, 6):
        manager.register_controller(f"controller-{number}")
    return manager


def test_distribution_and_reconstruction_with_three_active_controllers():
    manager = make_manager()
    manager.generate_and_distribute(secret=20261201)
    assert manager.reconstruct_from_active() == 20261201


def test_reconstruction_fails_when_fewer_than_threshold_are_active():
    manager = make_manager()
    manager.generate_and_distribute(secret=99)
    manager.set_controller_active("controller-2", False)
    manager.set_controller_active("controller-4", False)
    manager.set_controller_active("controller-5", False)
    with pytest.raises(ValueError, match="Not enough active shares"):
        manager.reconstruct_from_active()


def test_duplicate_controller_registration_is_rejected():
    manager = KDCManager()
    manager.register_controller("node-a")
    with pytest.raises(ValueError, match="already registered"):
        manager.register_controller("node-a")


def test_cannot_distribute_before_all_controllers_register():
    manager = KDCManager()
    manager.register_controller("node-a")
    with pytest.raises(ValueError, match="Register exactly"):
        manager.generate_and_distribute(secret=42)


def test_controller_capacity_is_enforced():
    manager = KDCManager(total_controllers=3, threshold=2)
    for name in ("a", "b", "c"):
        manager.register_controller(name)
    with pytest.raises(ValueError, match="capacity"):
        manager.register_controller("d")
