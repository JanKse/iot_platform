

from typing import Dict, Any
from ..dependencies import mongo_engine
from .modbus_protocol import ModbusProtocol
from .mqtt_protocol import MQTTProtocol
from .scheduler import JobScheduler
from ..model.model import (DeviceStatus, PGDeviceConfig)
from pydantic import UUID4
from ..crud.devices import (update_status)
from asyncpg import Pool



class DeviceManager:
    def __init__(self):
        self._protocols = {
            "mqtt": MQTTProtocol,
            "modbus": ModbusProtocol
        }
        self._devices: Dict[UUID4, Any] = {}
        self._scheduler = JobScheduler()

    def start_scheduler(self):
        self._scheduler.init_scheduler()

    def shutdown_scheduler(self):
        self._scheduler.shutdown()

    def add_device(self, dev_config: PGDeviceConfig) -> bool:
        
        if dev_config.id in self._devices:
            return False
        
        

        if dev_config.protocol_type not in self._protocols:
            return False
        
    
        protocol_class = self._protocols[dev_config.protocol_type]
        protocol = protocol_class()
        
        self._devices[dev_config.id] = {
            "config": dev_config,
            "protocol": protocol,
        }
        
        return True
    
    def get_devices(self) -> dict[UUID4,PGDeviceConfig]:
        return {id:dev["config"] for id, dev in self._devices.items()}
        
    
    async def connect_device(self, pool: Pool, id:UUID4) -> bool:

        if id not in self._devices:
            return False
        
        device = self._devices[id]
        device["config"].status = DeviceStatus.CONNECTING
        await update_status(pool=pool, dev_id=str(id), status=DeviceStatus.CONNECTING.value)
        
        try:
            result = await device["protocol"].connect(device["config"].connection_params)
            if not result:
                device["config"].status = DeviceStatus.ERROR
                await update_status(pool=pool, dev_id=str(id), status=DeviceStatus.ERROR.value)
                return False
            
            
            self._setup_save_job(id,5)
            
            device["config"].status = DeviceStatus.ONLINE
            await update_status(pool=pool, dev_id=str(id), status=DeviceStatus.ONLINE.value)
            return True
        except Exception as e:
            print(f"Chyba pri pripájaní zariadenia {id}: {e}")
            device["config"].status = DeviceStatus.ERROR
            await update_status(pool=pool, dev_id=str(id), status=DeviceStatus.ERROR.value)
            return False
        
    async def disconnect_device(self,pool: Pool, id:UUID4) -> None | PGDeviceConfig:
        if id not in self._devices:
            return None
        
        # update status
        device = self._devices[id]
        await device["protocol"].disconnect()
        device["config"].status = DeviceStatus.OFFLINE
        await update_status(pool=pool, dev_id=str(id), status=DeviceStatus.OFFLINE.value)
        # delete save and collect job
        self._delete_save_job(id)
        # remove divace from active device list
        self._devices.pop(id)
        return device["config"]
    
    def _setup_save_job(self, id: UUID4, interval_seconds: int= 60) -> bool:
        if id not in self._devices:
            return False
       

        device = self._devices[id]

        self._scheduler.add_job(device["protocol"].collect_and_save_data,
                                    'interval',
                                    seconds=interval_seconds,
                                    id=f'data_collector_{id}',
                                    args=[id, mongo_engine, self._scheduler])
    
        return True
        

    def _delete_save_job(self, id: UUID4) -> bool:
        if id not in self._devices:
            return False
        self._scheduler.remove_job(f'data_collector_{id}')
        return True