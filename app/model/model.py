from pydantic import BaseModel
from pydantic.networks import IPvAnyAddress 
from datetime import datetime
from typing import Dict, Any

class Device(BaseModel):
    id: int
    host: IPvAnyAddress 
    port: int
    comm_prt: str

class DeviceData(BaseModel):
    id: int
    timestamp: datetime
    values: Dict[str, Any]


class ResponseDeviceData(BaseModel):
    device_id: int
    timestamp: datetime
    pressure: int
    humidity: int
    temperature: int