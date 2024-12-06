from pymodbus.client import AsyncModbusTcpClient
from pymodbus.datastore import ModbusSimulatorContext
from aiohttp import web
import os
import asyncio
import logging
# client = ModbusTcpClient('127.0.0.1')   # Create client object
# client.connect()                           # connect to device
# client.write_coil(1, True, slave=1)        # set information in device
# result = client.read_holding_registers(0, 1, slave=1)  # get information from device
# print(result.registers[0])                      # use information
# client.close()                             # Disconnect device
logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)

class ModbusClient():

    def __init__(self,http_host,http_port):
        
        self.site = None
        self.runner: web.AppRunner
        self.serving: asyncio.Future = asyncio.Future()
        self.http_host = http_host
        self.http_port = http_port
        self.web_path = os.path.join(os.path.dirname(__file__), "web")
        self.web_app = web.Application()
        self.web_app.add_routes(
            [
                web.get("/api/ahoj", self.ahoj),
                web.post('/client/connect', self.connect_modbus_client),
                web.post('/client/disconnect', self.disconnect_modbus_client)
                
            ]
        )
        self.web_app.on_startup.append(self.start_modbus_clients)
        self.web_app.on_shutdown.append(self.stop_modbus_clients)
        


    async def run_forever(self,only_start=False):
        """Start modbus client and http server."""
        try:
            
            self.runner = web.AppRunner(self.web_app)
            await self.runner.setup()
            self.site = web.TCPSite(self.runner, self.http_host, self.http_port)
            await self.site.start()
        except Exception as exc:
            logging.error("Error starting http server, reason: {}", exc)
            raise exc
        logging.info("HTTP server started on (%s:%s)", self.http_host, self.http_port)
        if only_start:
            return
        await self.serving


    async def stop(self):
        """Stop modbus and http servers."""
        await self.runner.cleanup()
        self.site = None
        await asyncio.sleep(0)

    async def start_modbus_clients(self,app):
        try:
            # self.modbus_client = AsyncModbusTcpClient("127.0.0.1")
            # # modbus_client = web.AppKey("modbus_client", self.modbus_client)
            
            app[self.app_key_mbclients] = {}
            
            # if self.modbus_client.connected:
                # logging.info("Modbus client connected to 127.0.0.1")
        except Exception as exc:
            logging.error("Error modbus client connection, reason: {}", exc)
            raise exc
            

        # self.modbus_client_1 = AsyncModbusTcpClient("127.0.0.1")
        # await self.modbus_client.connect()
        # # app[self.api_key] = asyncio.create_task(self.modbus_client.se)
        # # app[self.api_key].set_name("simulator modbus client")

    async def stop_modbus_clients(self,app):
        print("Disconnect modbus client")
        self.modbus_client.close()

    async def ahoj(self,request):
        modbus_client = request.config_dict[self.app_key_mbclients]["1"]
        result = await modbus_client.read_holding_registers(0, 1, slave=1)
        result_int = result.registers[0]
        return web.Response(text=str(result_int))
    
    async def connect_modbus_client(self,request):
      
        try:
            request.app[self.app_key_mbclients]["1"] = AsyncModbusTcpClient("127.0.0.1")
            request.app[self.app_key_mbclients]["2"] = AsyncModbusTcpClient("192.168.216.114")
            await request.app[self.app_key_mbclients]["1"].connect()
            await request.app[self.app_key_mbclients]["2"].connect()
            if request.app[self.app_key_mbclients]["1"].connected:
                logging.info("Modbus client connected to 127.0.0.1")
            if request.app[self.app_key_mbclients]["2"].connected:
                logging.info("Modbus client connected to 192.168.216.114")
        except Exception as exc:
            logging.error("Error modbus client connection, reason: {}", exc)
            raise exc
        
        return web.Response(text=str(request.app[self.app_key_mbclients]["1"].connected))

    async def disconnect_modbus_client(self,request):
        print("Disconnect modbus client")
        self.modbus_client.close()
        return web.Response(text=str(self.modbus_client.connected))
        



async def run_async_client():
    pass

    task = ModbusClient("127.0.0.1","8080")
    await task.run_forever(only_start=False)

if __name__ == "__main__":
    asyncio.run(run_async_client(), debug=True)