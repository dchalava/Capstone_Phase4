from fastapi import APIRouter, status

from app.models import Device, DeviceCreate, DeviceProbeResponse, DeviceSummary, StatusUpdate
from app.services.probe import simulate_device_probe
from app.services.device_service import DeviceService


def create_devices_router(service: DeviceService) -> APIRouter:
    router = APIRouter(prefix="/devices", tags=["devices"])

    @router.post(
        "",
        response_model=Device,
        status_code=status.HTTP_201_CREATED,
        responses={
            status.HTTP_409_CONFLICT: {
                "description": "A device with this ID already exists.",
                "content": {
                    "application/json": {
                        "example": {"detail": "Device 1001 already exists"}
                    }
                },
            }
        },
    )
    def create_device(device: DeviceCreate) -> Device:
        return service.register(device)

    @router.get("", response_model=list[Device])
    def list_devices() -> list[Device]:
        return service.list()

    @router.get("/summary", response_model=DeviceSummary)
    def get_device_summary() -> DeviceSummary:
        return service.get_device_summary()

    @router.get(
        "/{device_id}/probe",
        response_model=DeviceProbeResponse,
        responses={
            status.HTTP_404_NOT_FOUND: {
                "description": "The requested device was not found.",
                "content": {
                    "application/json": {
                        "example": {"detail": "Device 1001 was not found"}
                    }
                },
            }
        },
    )
    async def probe_device(device_id: int) -> DeviceProbeResponse:
        service.get_device(device_id)
        result = await simulate_device_probe(str(device_id))
        return DeviceProbeResponse(**result)

    @router.get(
        "/{device_id}",
        response_model=Device,
        responses={
            status.HTTP_404_NOT_FOUND: {
                "description": "The requested device was not found.",
                "content": {
                    "application/json": {
                        "example": {"detail": "Device 1001 was not found"}
                    }
                },
            }
        },
    )
    def get_device(device_id: int) -> Device:
        return service.get(device_id)

    @router.patch(
        "/{device_id}/status",
        response_model=Device,
        responses={
            status.HTTP_404_NOT_FOUND: {
                "description": "The requested device was not found.",
                "content": {
                    "application/json": {
                        "example": {"detail": "Device 1001 was not found"}
                    }
                },
            }
        },
    )
    def update_device_status(device_id: int, changes: StatusUpdate) -> Device:
        return service.update_status(device_id, changes)

    return router