from typing import Protocol

from app.models import (
    AlertResponse,
    Device,
    DeviceCreate,
    DeviceStatus,
    DeviceUpdate,
    StatusUpdate,
)


class DeviceRepositoryProtocol(Protocol):
    def add_device(self, data: DeviceCreate | Device) -> Device: ...

    def list_devices(self) -> list[Device]: ...

    def get_device(self, device_id: int) -> Device | None: ...

    def update_status(
        self,
        device_id: int,
        status: DeviceStatus | StatusUpdate,
    ) -> Device | None: ...

    def save_alert(self, alert: AlertResponse) -> AlertResponse: ...

    def list_alerts(self) -> list[AlertResponse]: ...

    def delete_device(self, device_id: int) -> Device | None: ...


class InMemoryDeviceRepository:
    """Store device and alert data in memory for the lifetime of this instance."""

    def __init__(self) -> None:
        self._devices: dict[int, Device] = {}
        self._alerts: list[AlertResponse] = []
        self._next_device_id = 1

    def add_device(self, data: DeviceCreate | Device) -> Device:
        if isinstance(data, Device):
            device = data.model_copy(deep=True)
        else:
            device_id = data.device_id or self._next_device_id
            device = Device(
                device_id=device_id,
                **data.model_dump(exclude={"device_id"}),
            )
        if device.device_id in self._devices:
            raise ValueError(f"Device {device.device_id} already exists")
        self._devices[device.device_id] = device.model_copy(deep=True)
        self._next_device_id = max(self._next_device_id, device.device_id + 1)
        return device.model_copy(deep=True)

    def list_devices(self) -> list[Device]:
        return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: int) -> Device | None:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device is not None else None

    def update_status(
        self,
        device_id: int,
        status: DeviceStatus | StatusUpdate,
    ) -> Device | None:
        device = self._devices.get(device_id)
        if device is None:
            return None
        validated_status = status if isinstance(status, StatusUpdate) else StatusUpdate(status=status)
        updated = device.model_copy(update={"status": validated_status.status})
        self._devices[device_id] = updated
        return updated.model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        stored_alert = alert.model_copy(deep=True)
        self._alerts.append(stored_alert)
        return stored_alert.model_copy(deep=True)

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy(deep=True) for alert in self._alerts]

    def update_device(self, device_id: int, changes: DeviceUpdate) -> Device | None:
        device = self._devices.get(device_id)
        if device is None:
            return None
        updates = changes.model_dump(exclude_unset=True, exclude_none=True)
        updated = device.model_copy(update=updates)
        self._devices[device_id] = updated
        return updated.model_copy(deep=True)

    def delete_device(self, device_id: int) -> Device | None:
        device = self._devices.pop(device_id, None)
        return device.model_copy(deep=True) if device is not None else None

    def create(self, data: DeviceCreate) -> Device:
        return self.add_device(data)

    def list(self) -> list[Device]:
        return self.list_devices()

    def get(self, device_id: int) -> Device | None:
        return self.get_device(device_id)

    def update(self, device_id: int, changes: DeviceUpdate) -> Device | None:
        return self.update_device(device_id, changes)

    def delete(self, device_id: int) -> Device | None:
        return self.delete_device(device_id)


DeviceRepository = InMemoryDeviceRepository