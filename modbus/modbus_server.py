from pymodbus.server import  ModbusSimulatorServer, ModbusTcpServer

import logging
import asyncio

# Nastavenie loggingu
logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger()


class ModbusTCPServer():


    def __init__(self, config):
        self.modbus_server = ModbusTcpServer(config["data_store"],config["framer"],config["identity"],config["address"])
    

    async def start(self):
        try:
            logger.info("Modbus server starting on "+self.modbus_server.comm_params.source_address[0]+
                    ":"+self.modbus_server.comm_params.source_address[1])
            await self.modbus_server.serve_forever()
        except Exception as exc:
            logger.error("Error starting modbus server, reason: {}", exc)
            raise exc
        except asyncio.CancelledError as e:
            logger.info("Server end by user")
        
        