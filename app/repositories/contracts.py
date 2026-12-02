from typing import Protocol

from app.models import (
    AlertResponse,
    Device,
    DeviceCreate,
    DeviceStatus,
    DeviceUpdate,
    StatusUpdate,
)


class DeviceRepository(Protocol):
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

    def update_device(self, device_id: int, changes: DeviceUpdate) -> Device | None: ...

    def delete_device(self, device_id: int) -> Device | None: ...