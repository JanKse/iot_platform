from asyncpg import Pool
from ..model.model import (PGDeviceConfig, MongoDeviceData)
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio


async def get_all_devices(pool: Pool) -> list[PGDeviceConfig]:
     query = """
          SELECT public.devices.id,public.supported_protocols.name as protocol_type, public.devices.last_status, public.devices.status_changed, public.devices.description  FROM public.devices
          LEFT JOIN public.supported_protocols ON public.supported_protocols.id = public.devices.protocol_type 
           """
      
     async with pool.acquire() as connection:
          async with connection.transaction():
               records = await connection.fetch(query)

     tasks = [get_device_protocol_settings(pool, r["id"], r["protocol_type"]) for r in records]
    
    
     connection_params_list = await asyncio.gather(*tasks)

     device_list = [
        PGDeviceConfig(
            id=r["id"],
            description=str(r["description"]),
            protocol_type=r["protocol_type"],
            connection_params=connection_params,
            status=r["last_status"]
        )
        for r, connection_params in zip(records, connection_params_list)
    ]

     return device_list

async def get_device_data(pool: Pool,mongo_engine: AsyncIOMotorClient, dev_id: str):
     device_info, device_measurements = await asyncio.gather(*[get_divace_by_id(pool, dev_id)  , get_all_measurement(mongo_engine=mongo_engine, dev_id=dev_id)])
     
     if device_info is None or device_measurements == []:
          return None

     
     return {
          "device_info": device_info,
          "measurements": device_measurements
     }

async def get_divace_by_id(pool: Pool, dev_id: str) -> None | PGDeviceConfig:
    
    query = """
          SELECT public.devices.id,public.supported_protocols.name as protocol_type, public.devices.last_status, public.devices.status_changed, public.devices.description  FROM public.devices
          LEFT JOIN public.supported_protocols ON public.supported_protocols.id = public.devices.protocol_type 
          WHERE public.devices.id = $1 
          """

    async with pool.acquire() as connection:
            async with connection.transaction():
               
               r = await connection.fetchrow(query,dev_id)
               connection_params = await get_device_protocol_settings(pool, r["id"], r["protocol_type"])
               device = PGDeviceConfig(
                    id=r["id"],
                    description=str(r["description"]),
                    protocol_type=r["protocol_type"],
                    connection_params=connection_params,
                    status = r["last_status"]
               )
               return device
            
async def get_device_protocol_settings(pool: Pool, dev_id: str, protocol_type: str) -> dict | None :
     query_modbus = """
          SELECT host, port, last_registers FROM public.modbus_settings
          LEFT JOIN public.devices ON public.devices.id = public.modbus_settings.dev_id
          WHERE public.modbus_settings.dev_id = $1
          """
     query_mqqt = """
          SELECT broker, port, last_topics FROM public.mqtt_settings
          LEFT JOIN public.devices ON public.devices.id = public.mqtt_settings.dev_id
          WHERE public.mqtt_settings.dev_id = $1
     """
     query = """"""
     if protocol_type == 'modbus':
          query = query_modbus
     elif protocol_type == 'mqtt':
          query = query_mqqt
     else:
          return None

     async with pool.acquire() as connection:
          async with connection.transaction():
               r = await connection.fetchrow(query, dev_id)
               connection_params = dict(r)
               if connection_params.get("host", None) is not None:
                    connection_params["host"] = str(connection_params["host"])
               return connection_params

async def create(pool: Pool, device: PGDeviceConfig) -> int | None:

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


async def delete(pool: Pool, dev_id: str) -> bool | None:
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


async def update_status(pool: Pool, dev_id: str, status: int):
     query = """
     UPDATE public.devices
     SET 
          last_status = $2,
          status_changed = NOW()
     WHERE id = $1;
     """
     async with pool.acquire() as connection:
          async with connection.transaction():
               id = await connection.fetchval(
                    query,
                    dev_id,
                    status)
                    
     return id

async def get_measurement(mongo_engine: AsyncIOMotorClient, dev_id: int, measurement: str, database_name: str = "devices_timedb", collection_name: str = "device_measurements"):
     try:
          db = mongo_engine[database_name]
          collection = db[collection_name]
          docs = await collection.find({"metadata.dev_id":dev_id},{'_id': 0, "timestamp": 1, "metadata": 1, measurement: 1}).to_list()
          return docs

     except Exception as e:
          print(f"Error when reading data: {str(e)}")
          return []

async def get_all_measurement(mongo_engine: AsyncIOMotorClient, dev_id: str, database_name: str = "devices_timedb", collection_name: str = "device_measurements"):
     try:
          db = mongo_engine[database_name]
          collection = db[collection_name]
         
          docs = await collection.find({"metadata.dev_id":dev_id},{'_id': 0}).to_list()
         
          return docs
     except Exception as e:
          print(f"Error when reading data: {str(e)}")
          return []
         

async def write_data(device_data: MongoDeviceData, mongo_engine: AsyncIOMotorClient, database_name: str = "devices_timedb", collection_name: str = "device_measurements") -> bool:
     try:
          
          db = mongo_engine[database_name]
          collection = db[collection_name]

          document = {
            "timestamp": device_data.timestamp,
            "metadata": {
                "dev_id": device_data.id
            },
            "measurements": device_data.values  # rozbalenie hodnôt priamo do dokumentu
        }
          result = await collection.insert_one(document)
          return result.acknowledged

     except Exception as e:
          print(f"Error when writing data: {str(e)}")
          return False