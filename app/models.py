from datetime import datetime
from ipaddress import IPv4Address
from typing import Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


def _validate_ipv4(value: str) -> str:
    try:
        return str(IPv4Address(value))
    except ValueError as error:
        raise ValueError("ip_address must be a valid IPv4 address") from error


class DeviceCreate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "device_id": 1001,
                    "name": "Core router",
                    "device_type": "router",
                    "ip_address": "192.0.2.10",
                    "status": "online",
                }
            ]
        }
    )

    device_id: int | None = Field(default=None, ge=1)
    name: str = Field(min_length=1, max_length=100)
    device_type: DeviceType
    ip_address: str = Field(validation_alias=AliasChoices("ip_address", "address"))
    status: DeviceStatus = "online"

    @field_validator("ip_address")
    @classmethod
    def validate_ip_address(cls, value: str) -> str:
        return _validate_ipv4(value)


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    device_id: int = Field(validation_alias=AliasChoices("device_id", "id"))
    name: str
    device_type: DeviceType
    ip_address: str = Field(validation_alias=AliasChoices("ip_address", "address"))
    status: DeviceStatus = "online"

    @field_validator("ip_address")
    @classmethod
    def validate_ip_address(cls, value: str) -> str:
        return _validate_ipv4(value)

    @property
    def id(self) -> int:
        return self.device_id

    @property
    def address(self) -> str:
        return self.ip_address


class StatusUpdate(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"status": "offline"}]}
    )

    status: DeviceStatus


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[DeviceType]


class DeviceProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool


class AlertResponse(BaseModel):
    device_id: int
    message: str
    timestamp: datetime


class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    device_type: DeviceType | None = None
    ip_address: str | None = Field(
        default=None,
        validation_alias=AliasChoices("ip_address", "address"),
    )
    status: DeviceStatus | None = None

    @field_validator("ip_address")
    @classmethod
    def validate_ip_address(cls, value: str | None) -> str | None:
        return _validate_ipv4(value) if value is not None else None


Device = DeviceResponse