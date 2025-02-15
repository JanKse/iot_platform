from .base_protocol import CommProtocol
from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException
from typing import Dict, Any, Optional
from ..model.model import (MongoDeviceData)
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from ..crud.devices import write_data
from pydantic import UUID4
from .scheduler import JobScheduler
from fastapi import HTTPException


class ModbusProtocol(CommProtocol):
    def __init__(self):
        self.client: Optional[AsyncModbusTcpClient] = None
        self.connected = False

    async def connect(self, config: Dict[str, Any]) -> bool:
        try:

            host = config.get('host', 'localhost')
            port = config.get('port', 502)
            self.client = AsyncModbusTcpClient(
                host=host,
                port=port,
                timeout=3,
                reconnect_delay=0
            )
            await self.client.connect()
            if self.client.connected:
                self.connected = True
                print(f"Connected to Modbus server {host}:{port}")
                return True

            return False
        except Exception as e:
            print(f"Error while connecting to Modbus server: {e}")
            return False

    async def disconnect(self) -> bool:
        if self.client:
            self.client.close()

        if not self.client.connected:
            self.connected = False 
            return True
        
        return False

    async def send_data(self, data):
        raise NotImplementedError

    async def recieve_data(self) -> Optional[Any]:
        if not self.connected or not self.client:
            return None
        
        try:
            rr = await self.client.read_holding_registers(0, count=3, slave=1)
        
            values = {
                "temperature": rr.registers[0],
                "humidity": rr.registers[1],
                "pressure": rr.registers[2]
            }
        
            if not rr.isError():
                print(values)
            return None
        
        except ModbusException as e:
            print(f"Modbus chyba: {e}")
            return None
        
    async def collect_and_save_data(self, id: UUID4, mongo_engine: AsyncIOMotorClient, scheduler: JobScheduler):
        """Metóda pre zber dát z konkrétneho zariadenia - volaná z manažéra"""
        if not self.connected or not self.client:
            return None
        
        try:
            
            rr = await self.client.read_holding_registers(0, count=3, slave=1)
            
            values = {
                "temperature": rr.registers[0],
                "humidity": rr.registers[1],
                "pressure": rr.registers[2]
            }

            if not rr.isError():
                device_data = MongoDeviceData(id=str(id),timestamp=datetime.now(timezone.utc) ,values=values)
                await write_data(device_data=device_data, mongo_engine=mongo_engine)
        
        except Exception as e:
            scheduler.remove_job(f'data_collector_{id}')
            print(f"Modbus chyba: {e}")
            