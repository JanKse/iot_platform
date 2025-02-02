

from typing import Dict, Any
from enum import Enum, auto
from dataclasses import dataclass
# from motor.motor_asyncio import AsyncIOMotorClient
from .modbus_protocol import ModbusProtocol
from .mqtt_protocol import MQTTProtocol
from .scheduler import JobScheduler


class DeviceStatus(Enum):
    OFFLINE = auto()
    ONLINE = auto()
    ERROR = auto()
    CONNECTING = auto()

@dataclass
class DeviceConfig:
    dev_id: str
    protocol_type: str
    connection_params: Dict[str, Any]
    description: str = ""


class DeviceManager:
    def __init__(self):
        self._protocols = {
            "mqtt": MQTTProtocol,
            "modbus": ModbusProtocol
        }
        self._devices: Dict[str, Any] = {}
        self._scheduler = JobScheduler()

    def start_scheduler(self):
        self._scheduler.init_scheduler()

    def shutdown_scheduler(self):
        self._scheduler.shutdown()

    def add_device(self, dev_config:DeviceConfig) -> bool:
        if dev_config.dev_id in self._devices:
            return False
        
        if dev_config.protocol_type not in self._protocols:
            return False
        

        protocol_class = self._protocols[dev_config.protocol_type]
        protocol = protocol_class()
        
        self._devices[dev_config.dev_id] = {
            "config": dev_config,
            "protocol": protocol,
            "status": DeviceStatus.OFFLINE
        }
        return True
    
    def get_devices(self) -> Dict[str, Any]:
        return {outer_k: {inner_k: inner_v 
           for inner_k, inner_v in outer_v.items() if inner_k != 'protocol'} 
            for outer_k, outer_v in self._devices.items()}
        
    
    async def connect_device(self, dev_id:str) -> bool:
        if dev_id not in self._devices:
            return False
        
        device = self._devices[dev_id]
        device["status"] = DeviceStatus.CONNECTING

        try:
            result = await device["protocol"].connect(device["config"].connection_params)
            if not result:
                device["status"] = DeviceStatus.ERROR
                return False
            
            
            self._setup_save_job(dev_id,5)
            
            device["status"] = DeviceStatus.ONLINE
            return True
        except Exception as e:
            print(f"Chyba pri pripájaní zariadenia {dev_id}: {e}")
            device["status"] = DeviceStatus.ERROR
            return False
        
    async def disconnect_device(self, dev_id:str) -> bool:
        if dev_id not in self._devices:
            return False
        
        device = self._devices[dev_id]
        await device["protocol"].disconnect()
        device["status"] = DeviceStatus.OFFLINE
        self._delete_save_job(dev_id)
        return True
    
    def _setup_save_job(self, dev_id: str, interval_seconds: int= 60):
        if dev_id not in self._devices:
            return False
        
        device = self._devices[dev_id]

        self._scheduler.add_job(device["protocol"].collect_and_save_data,
                                'interval',
                                seconds=interval_seconds,
                                id=f'data_collector_{dev_id}',
                                args=[dev_id])
        
        return True
        

    def _delete_save_job(self, dev_id: str):
        if dev_id not in self._devices:
            return False 
        self._scheduler.remove_job(f'data_collector_{dev_id}')