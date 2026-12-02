from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.repositories.device_repository import InMemoryDeviceRepository
from app.routes.alerts import create_alerts_router
from app.routes.devices import create_devices_router
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


def create_app() -> FastAPI:
    repository = InMemoryDeviceRepository()
    service = DeviceService(repository)
    application = FastAPI(title="NetPluse API")
    application.include_router(create_devices_router(service))
    application.include_router(create_alerts_router(service))

    @application.exception_handler(DeviceAlreadyExistsError)
    async def device_already_exists_handler(
        request: Request,
        error: DeviceAlreadyExistsError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(error)},
        )

    @application.exception_handler(DeviceNotFoundError)
    async def device_not_found_handler(
        request: Request,
        error: DeviceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(error)},
        )

    @application.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()