from fastapi import APIRouter, HTTPException, status

from app.models import Device, DeviceCreate, StatusUpdate
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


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
        try:
            return service.register(device)
        except DeviceAlreadyExistsError as error:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    @router.get("", response_model=list[Device])
    def list_devices() -> list[Device]:
        return service.list()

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
        try:
            return service.get(device_id)
        except DeviceNotFoundError as error:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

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
        try:
            return service.update_status(device_id, changes)
        except DeviceNotFoundError as error:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

    return router