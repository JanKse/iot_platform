from asyncpg import Pool, Record
from ..model.model import (Device, DeviceData)
from motor.motor_asyncio import AsyncIOMotorClient


async def get_divace_by_id(pool: Pool, dev_id: int) -> Record:
    async with pool.acquire() as connection:
            async with connection.transaction():
                r = await connection.fetchrow(f"SELECT * FROM public.devices WHERE id={str(dev_id)} AND comm_prt='modbus'")
                return r
            

async def create(pool: Pool, device: Device) -> int | None:

     query = """
        INSERT INTO devices (id, host, port, comm_prt)
        VALUES ($1, $2, $3, $4)
        RETURNING id
    """

     async with pool.acquire() as connection:
          async with connection.transaction():
               dev_id = await connection.fetchval(
                    query,
                    device.id,
                    str(device.host),
                    device.port,
                    device.comm_prt)
     return dev_id

     


async def delete(pool: Pool, dev_id: int) -> bool | None:
     query = """
        DELETE FROM devices 
        WHERE id = $1 
        RETURNING id
     """
    
     async with pool.acquire() as connection:
          async with connection.transaction():
          # fetchval vráti None ak zariadenie neexistuje
               result = await connection.fetchval(query, dev_id)
               return result is not None


async def get_measurement(mongo_engine: AsyncIOMotorClient, dev_id: int, measurement: str, database_name: str = "devices_timedb", collection_name: str = "device_measurements"):
     try:
          db = mongo_engine[database_name]
          collection = db[collection_name]
          docs = await collection.find({"metadata.device_id":dev_id},{'_id': 0, "timestamp": 1, "metadata": 1, measurement: 1}).to_list()
          return docs

     except Exception as e:
          print(f"Error when reading data: {str(e)}")
          return []
          

async def write_data(device_data: DeviceData, mongo_engine: AsyncIOMotorClient, database_name: str = "devices_timedb", collection_name: str = "device_measurements") -> bool:
     try:
          
          db = mongo_engine[database_name]
          collection = db[collection_name]

          document = {
            "device_id": device_data.id,
            "timestamp": device_data.timestamp,
            "metadata": {
                "device_id": device_data.id
            },
            **device_data.values  # rozbalenie hodnôt priamo do dokumentu
        }
          result = await collection.insert_one(document)
          return result.acknowledged

     except Exception as e:
          print(f"Error when writing data: {str(e)}")
          return False