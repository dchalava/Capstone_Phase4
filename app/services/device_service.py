from __future__ import annotations

from app.events import DeviceEvent, create_offline_alert, publish
from app.models import AlertResponse, Device, DeviceCreate, DeviceStatus, StatusUpdate
from app.repositories.device_repository import DeviceRepositoryProtocol


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepositoryProtocol) -> None:
        self.repository = repository

    def register(self, data: DeviceCreate | Device) -> Device:
        device_id = data.device_id
        if device_id is not None and self.repository.get_device(device_id) is not None:
            raise DeviceAlreadyExistsError(f"Device {device_id} already exists")
        try:
            device = self.repository.add_device(data)
        except ValueError as error:
            raise DeviceAlreadyExistsError(str(error)) from error
        publish(DeviceEvent("device.created", device.device_id, device.model_dump()))
        return device

    def list(self) -> list[Device]:
        return self.repository.list_devices()

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()

    def get(self, device_id: int) -> Device:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} was not found")
        return device

    def update_status(
        self,
        device_id: int,
        status: DeviceStatus | StatusUpdate,
    ) -> Device:
        current = self.get(device_id)
        requested_status = status if isinstance(status, StatusUpdate) else StatusUpdate(status=status)
        updated = self.repository.update_status(device_id, requested_status)
        if updated is None:
            raise DeviceNotFoundError(f"Device {device_id} was not found")
        if current.status == "online" and updated.status == "offline":
            create_offline_alert(self.repository, device_id)
        publish(DeviceEvent("device.updated", updated.device_id, updated.model_dump()))
        return updated

    def delete(self, device_id: int) -> Device:
        device = self.repository.delete_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} was not found")
        publish(DeviceEvent("device.deleted", device.device_id, device.model_dump()))
        return device