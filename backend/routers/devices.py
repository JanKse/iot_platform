from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from ..dependencies import PGPool, mongo_engine
from ..tasks.devices import (collect_and_store_data)
from ..tasks.scheduler import scheduler
from pymodbus.client import AsyncModbusTcpClient
from ..crud.devices import (
     get_divace_by_id,
     create,
     delete,
     get_measurement
     )
from ..model.model import(Device)
from..device_manager import DeviceManager, DeviceConfig
from ..constants import (MQTT_TOPIC, MQTT_BROKER, MQTT_PORT)
# from ..mqqt.mqqt_handler import MQTTHandler


router = APIRouter()
modbus_devices: dict[int, AsyncModbusTcpClient] = {}
# mqqt_client = MQTTHandler(MQTT_TOPICS)
device_manager = DeviceManager()

@router.get("/device/{dev_id}")
async def device_info_by_id(pool: PGPool, dev_id: str):
    r = await get_divace_by_id(pool, dev_id)

    if r is None:
        return {"msg": "Device not found"}

    return r


@router.get("/device/{dev_id}/{measurement}")
async def read_measurement(dev_id: int, measurement: str):
    result = await get_measurement(mongo_engine=mongo_engine, dev_id=dev_id, measurement=measurement)
    return JSONResponse(content=jsonable_encoder(result))
            

@router.get("/status")
def get_status():
     return {
        "scheduler_running": scheduler.running,
        "job_count": len(scheduler.get_jobs())
    }


@router.post("/device/{dev_id}/{protocol}/connect")
async def connect_device(pool: PGPool, dev_id: str, protocol:str):

    mqtt_params={
            "broker": MQTT_BROKER,
            "port": int(MQTT_PORT),
            "topic": MQTT_TOPIC
        }

    device = DeviceConfig(dev_id="10",protocol_type=protocol, connection_params=mqtt_params, description="trala")
    modbus_device_config = DeviceConfig(
            dev_id="PLC1",
            protocol_type="modbus",
            connection_params={"host": "192.168.0.211", "port": 502},
            description="Výrobná linka 1"
        )
    
    r = await device_manager.add_device(device)
    r = await device_manager.add_device(modbus_device_config)
    print(device_manager.get_devices())
    connected = await device_manager.connect_device(dev_id)
    
    if r:
        return {"device": dev_id,
                "status":connected}
    
    
@router.post("/device/{dev_id}/disconnect")
async def disconnect_device(dev_id:str):
    await device_manager.disconnect_device(dev_id=dev_id)
           
            
# @router.post("/device/{dev_id}/modbus/connect")
# async def connect_device(pool: PGPool, dev_id: int):
#     r = await get_divace_by_id(pool, dev_id)
  
#     if r is None:
#         return {"msg": "Device not found"}
    
#     host = str(r["host"])
#     port = r["port"]    
#     modbus_devices[dev_id] = AsyncModbusTcpClient(host=host,port=port,timeout=3, reconnect_delay=0)
#     await modbus_devices[dev_id].connect()

#     if modbus_devices[dev_id].connected:
#         print("Connect modbus client: {host}:{port}".format(host=modbus_devices[dev_id].comm_params.host, port=modbus_devices[dev_id].comm_params.port))
#         scheduler.add_job(collect_and_store_data, id=f'job_{dev_id}', args=[modbus_devices[dev_id],mongo_engine,dev_id, f'job_{dev_id}'],  trigger ='interval', seconds=5)
#         return {"device": dev_id,
#                 "host": modbus_devices[dev_id].comm_params.host,
#                 "port": modbus_devices[dev_id].comm_params.port,
#                 "connection_status": modbus_devices[dev_id].connected,
#                 "scheduler_running": scheduler.running,
#                 "job_count": len(scheduler.get_jobs())
#             }
    
#     return {"msg": f'Failed to connect Connect call failed ({modbus_devices[dev_id].comm_params.host}:{modbus_devices[dev_id].comm_params.port})'}
   


# @router.post("/device/{dev_id}/modbus/disconnect")
# def disconnect_device(dev_id):
#      if not modbus_devices[dev_id].connected:
#           return

#      modbus_devices[dev_id].close()
#      scheduler.remove_job(job_id=f'job_{dev_id}')
#      return {
#         "scheduler_running": scheduler.running,
#         "job_count": len(scheduler.get_jobs())
#      }

# @router.post("/device")
# async def create_device(pool: PGPool, device: Device):
#      dev_id = await create(pool=pool, device=device)
#      return {"dev_id": dev_id}




# @router.delete("/device/{dev_id}")
# async def delete_device(pool: PGPool, dev_id: int):
#     result = await delete(pool=pool, dev_id=dev_id)
#     if result is None:
#         return {"msg": "Device not found"}
    
#     return {"dev_id": dev_id}


# @router.post("/device/{dev_id}/mqqt/connect")
# def connect_mqqt_device(dev_id: int):
   
    
#     code = mqqt_client.connect()
#     return {"device": dev_id,
#                 "code": code,}



# @router.post("/device/{dev_id}/subscribe/{topic}")
# def subscribe_to_topic(dev_id:int, topic: str):
#     try:
#         mqqt_client.client.subscribe(f"devices/{dev_id}/{topic}")
      
#         return {"status": "Successfully subscribed", "topic": topic}
#     except Exception as e:
#         return {"status": "Error subscribing", "error": str(e)}
    

# @router.post("/device/{dev_id}/unsubscribe/{topic}")
# def unsubscribe_to_topic(dev_id:int, topic: str):
#     try:
#         mqqt_client.client.unsubscribe(f"devices/{dev_id}/{topic}")
      
#         return {"status": "Successfully unsubscribed", "topic": topic}
#     except Exception as e:
#         return {"status": "Error subscribing", "error": str(e)}