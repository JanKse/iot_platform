from pydantic import BaseModel
from pydantic import UUID4
from datetime import datetime
from typing import Any
from enum import Enum




class DeviceStatus(Enum):
    OFFLINE = 0
    ONLINE = 1
    ERROR = 2
    CONNECTING = 3

class PGDeviceBase(BaseModel):
    id: UUID4
    protocol_type: str 
    description: str
    status: DeviceStatus

class PGDeviceConfig(PGDeviceBase):
    connection_params: dict[str, Any]

class MongoDeviceBase(BaseModel):
    id: str

class MongoDeviceData(MongoDeviceBase):
    timestamp: datetime
    values: dict[str, Any]


class MongoResponseDeviceData(MongoDeviceBase):
    timestamp: datetime
    pressure: int
    humidity: int
    temperature: int