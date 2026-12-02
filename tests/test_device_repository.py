from datetime import datetime, timezone

from app.models import AlertResponse, DeviceCreate, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository


def test_repository_stores_devices_and_alerts_without_exposing_mutable_state() -> None:
    repository = InMemoryDeviceRepository()
    created = repository.add_device(
        DeviceCreate(name="Edge", device_type="router", ip_address="192.0.2.1")
    )
    created.name = "Changed return value"
    assert repository.get_device(created.device_id).name == "Edge"

    listed_device = repository.list_devices()[0]
    listed_device.ip_address = "192.0.2.2"
    updated = repository.update_status(created.device_id, StatusUpdate(status="offline"))
    updated.status = "online"
    stored_device = repository.get_device(created.device_id)
    assert stored_device.ip_address == "192.0.2.1"
    assert stored_device.status == "offline"

    alert = AlertResponse(
        device_id=created.device_id,
        message="Device offline",
        timestamp=datetime.now(timezone.utc),
    )
    saved_alert = repository.save_alert(alert)
    alert.message = "Changed input"
    saved_alert.message = "Changed return value"
    listed_alert = repository.list_alerts()[0]
    listed_alert.message = "Changed listed value"
    assert repository.list_alerts()[0].message == "Device offline"

    another_repository = InMemoryDeviceRepository()
    assert another_repository.list_devices() == []
    assert another_repository.list_alerts() == []