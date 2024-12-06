from pymodbus.client import AsyncModbusTcpClient
from pymodbus.datastore import ModbusSimulatorContext
from pymodbus import ModbusException
import asyncio
from asyncpg import Record
from typing import Any
import logging
from dataclasses import dataclass

@dataclass
class MbClient:
    async_client: AsyncModbusTcpClient
    task: asyncio.Task



class MbClientsManager():
     mb_clients: dict[str, MbClient]

     def __init__(self, mongo_db,pg_db):
        self.mb_clients = {}
        self.mongo_db = mongo_db
        self.pg_db = pg_db

     def test_callback(self,status):
         logging.info("reconnect: "+str(status))

     async def connect_mb_client(self,dev_id) -> bool:
          
          r = await self.get_device_info_by_id(dev_id)

          if r is None:
              return False
         
          host = r["host"]
          port = r["port"]
          logging.info(host)
          client = AsyncModbusTcpClient(host=str(host),port=port,timeout=3, reconnect_delay=0,on_connect_callback=self.test_callback)

          self.mb_clients[dev_id] = MbClient(client,asyncio.create_task(client.connect()))
          await self.mb_clients[dev_id].task

          logging.info("Connect modbus client: {host}:{port}".format(host=client.comm_params.host, port=client.comm_params.port))
          return self.mb_clients[dev_id].async_client.connected

       


     def disconnect_mb_client(self, dev_id) -> bool | None:

          if dev_id not in self.mb_clients:
              return None

          self.mb_clients[dev_id].async_client.close()
          self.mb_clients[dev_id].task.cancel()
          logging.info("Disconnect modbus client: {host}:{port}".format(host=self.mb_clients[dev_id].async_client.comm_params.host, port=self.mb_clients[dev_id].async_client.comm_params.port))
          connected = self.mb_clients[dev_id].async_client.connected
          self.mb_clients.pop(dev_id)
          return connected
    
     async def get_device_info_by_id(self, dev_id) -> Any:
        # Take a connection from the pool.
        async with self.pg_db.acquire() as connection:
            # Open a transaction.
            async with connection.transaction():
                # Run the query passing the request argument.
                r = await connection.fetchrow(f"SELECT * FROM public.devices WHERE id={dev_id} AND comm_prt='modbus'")
                return r
         

     def read_register(self):
         pass
    
     def get_client_info(self) :
         pass
        
     async def server_exists(self, dev_id) -> bool | Record:
          r = await self.get_device_info_by_id(dev_id=dev_id)
          if r is not None:
               return r
          return None 

     def add_to_db(self,dev_id) -> bool:
         pass
    
     def delete_from_db(self,dev_id) -> bool:
         pass
    
     def save_register_to_db(self) -> bool:
         pass