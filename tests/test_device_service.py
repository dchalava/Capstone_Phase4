import asyncio
from datetime import datetime, timezone

import pytest

from app.models import DeviceCreate, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.probe import simulate_device_probe
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service_and_repository() -> tuple[InMemoryDeviceRepository, DeviceService]:
    repository = InMemoryDeviceRepository()
    return repository, DeviceService(repository)


def test_register_device(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    _, service = service_and_repository
    registered = service.register(
        DeviceCreate(name="Core router", device_type="router", ip_address="192.0.2.1")
    )

    assert registered.device_id == 1
    assert registered.status == "online"
    assert service.get(registered.device_id) == registered


def test_duplicate_registration_raises_error(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    _, service = service_and_repository
    device = DeviceCreate(
        device_id=21,
        name="Core router",
        device_type="router",
        ip_address="192.0.2.1",
    )
    service.register(device)

    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device)


def test_missing_device_raises_error(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    _, service = service_and_repository

    with pytest.raises(DeviceNotFoundError):
        service.get(404)
    with pytest.raises(DeviceNotFoundError):
        service.update_status(404, StatusUpdate(status="offline"))


def test_initial_offline_registration_does_not_create_alert(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    repository, service = service_and_repository
    registered = service.register(
        DeviceCreate(
            name="Offline server",
            device_type="server",
            ip_address="192.0.2.2",
            status="offline",
        )
    )

    assert registered.status == "offline"
    assert repository.list_alerts() == []


def test_online_to_offline_creates_one_alert(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    repository, service = service_and_repository
    device = service.register(
        DeviceCreate(name="Switch", device_type="switch", ip_address="192.0.2.3")
    )

    updated = service.update_status(device.device_id, StatusUpdate(status="offline"))
    alerts = repository.list_alerts()

    assert updated.status == "offline"
    assert len(alerts) == 1
    assert alerts[0].device_id == device.device_id
    assert alerts[0].message == f"Device {device.device_id} went offline."
    assert alerts[0].timestamp.tzinfo is not None
    assert alerts[0].timestamp.utcoffset() == datetime.now(timezone.utc).utcoffset()


def test_repeated_offline_update_does_not_create_another_alert(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    repository, service = service_and_repository
    device = service.register(
        DeviceCreate(name="Server", device_type="server", ip_address="192.0.2.4")
    )

    service.update_status(device.device_id, StatusUpdate(status="offline"))
    service.update_status(device.device_id, StatusUpdate(status="offline"))

    assert len(repository.list_alerts()) == 1


def test_empty_device_summary(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    _, service = service_and_repository

    assert service.get_device_summary().model_dump() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_summary_has_sorted_unique_types_and_correct_status_counts(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    _, service = service_and_repository
    devices = [
        DeviceCreate(name="Switch A", device_type="switch", ip_address="192.0.2.10"),
        DeviceCreate(name="Router", device_type="router", ip_address="192.0.2.11"),
        DeviceCreate(name="Server", device_type="server", ip_address="192.0.2.12"),
        DeviceCreate(name="Switch B", device_type="switch", ip_address="192.0.2.13"),
    ]
    registered = [service.register(device) for device in devices]
    service.update_status(registered[1].device_id, StatusUpdate(status="offline"))

    assert service.get_device_summary().model_dump() == {
        "total_devices": 4,
        "online_count": 3,
        "offline_count": 1,
        "device_types": ["router", "server", "switch"],
    }


def test_simulated_probe_result(
    service_and_repository: tuple[InMemoryDeviceRepository, DeviceService],
) -> None:
    repository, service = service_and_repository
    device = service.register(
        DeviceCreate(name="Probe router", device_type="router", ip_address="192.0.2.20")
    )

    result = asyncio.run(simulate_device_probe("router-1"))

    assert result == {
        "device_id": "router-1",
        "reachable": True,
        "simulated": True,
    }
    assert service.get(device.device_id).status == "online"
    assert repository.list_alerts() == []