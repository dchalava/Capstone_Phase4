from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from app.models import AlertResponse

if TYPE_CHECKING:
    from app.repositories.device_repository import DeviceRepositoryProtocol


@dataclass(frozen=True)
class DeviceEvent:
    name: str
    device_id: int
    payload: dict[str, Any]


def publish(event: DeviceEvent) -> None:
    """Publish a domain event; replace this hook when an event transport is added."""
    print(f"{event.name}: device_id={event.device_id}")


def create_offline_alert(
    repository: DeviceRepositoryProtocol,
    device_id: int,
) -> None:
    alert = AlertResponse(
        device_id=device_id,
        message=f"Device {device_id} went offline.",
        timestamp=datetime.now(timezone.utc),
    )
    repository.save_alert(alert)