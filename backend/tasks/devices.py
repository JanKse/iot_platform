from pymodbus.client import AsyncModbusTcpClient
from .scheduler import scheduler
from motor.motor_asyncio import AsyncIOMotorClient
from ..crud.devices import (write_data)
from ..model.model import (DeviceData)
from datetime import datetime, timezone

async def collect_and_store_data(client: AsyncModbusTcpClient,mongo_engine: AsyncIOMotorClient, dev_id: int, job_id: str):
    try:
        
        rr = await client.read_holding_registers(0, count=3, slave=1)
        
        values = {
            "temperature": rr.registers[0],
            "humidity": rr.registers[1],
            "pressure": rr.registers[2]
        }
        
        device_data = DeviceData(id=dev_id,timestamp=datetime.now(timezone.utc) ,values=values)
        await write_data(device_data=device_data, mongo_engine=mongo_engine)
        
    except Exception as e:
        scheduler.remove_job(job_id)
        print(e)
   
    




    
    