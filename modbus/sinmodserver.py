from modbus_server import ModbusTCPServer 
from pymodbus.device import ModbusDeviceIdentification
from pymodbus import FramerType
from pymodbus.datastore import ModbusSequentialDataBlock
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext

import asyncio


async def run_async_server():

    store = ModbusSlaveContext(
        di=ModbusSequentialDataBlock(0, [0]*100),    # Discrete Inputs
        co=ModbusSequentialDataBlock(0, [0]*100),    # Coils
        hr=ModbusSequentialDataBlock(0, [3]*100),    # Holding Registers
        ir=ModbusSequentialDataBlock(0, [0]*100)     # Input Registers
    )

    context = ModbusServerContext(slaves=store, single=True)


    server_config = {
        "data_store" : context,
        "framer" : FramerType.SOCKET ,
        "identity" : ModbusDeviceIdentification(
            info_name={
                "VendorName": "Sinus Generator",
                "ProductCode": "SIN-2024",
                "VendorUrl": "https://github.com/example",
                "ProductName": "Sinus Modbus Server",
                "ModelName": "Sinus Generator v1.0",
                "MajorMinorRevision": "1.0.0"
            }),
        "address" : ("127.0.0.1","502"),
        }
    
    modbus_server = ModbusTCPServer(server_config)

    await modbus_server.start()
    
    # await server_run.run_forever(only_start=True)
    

if __name__ == "__main__":
    asyncio.run(run_async_server())