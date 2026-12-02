from fastapi import FastAPI

from app.repositories.device_repository import InMemoryDeviceRepository
from app.routes.alerts import create_alerts_router
from app.routes.devices import create_devices_router
from app.services.device_service import DeviceService


def create_app() -> FastAPI:
    repository = InMemoryDeviceRepository()
    service = DeviceService(repository)
    application = FastAPI(title="NetPluse API")
    application.include_router(create_devices_router(service))
    application.include_router(create_alerts_router(service))

    @application.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()