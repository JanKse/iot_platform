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
from paho.mqtt.client import Client
from ..constants import (MQTT_BROKER, MQTT_PORT, MQTT_TOPIC)



router = APIRouter()
modbus_devices: dict[int, AsyncModbusTcpClient] = {}
mqqt_clients: dict[int, Client] = {}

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



            
@router.post("/device/{dev_id}/modbus/connect")
async def connect_device(pool: PGPool, dev_id: int):
    r = await get_divace_by_id(pool, dev_id)
  
    if r is None:
        return {"msg": "Device not found"}
    
    host = str(r["host"])
    port = r["port"]    
    modbus_devices[dev_id] = AsyncModbusTcpClient(host=host,port=port,timeout=3, reconnect_delay=0)
    await modbus_devices[dev_id].connect()

    if modbus_devices[dev_id].connected:
        print("Connect modbus client: {host}:{port}".format(host=modbus_devices[dev_id].comm_params.host, port=modbus_devices[dev_id].comm_params.port))
        scheduler.add_job(collect_and_store_data, id=f'job_{dev_id}', args=[modbus_devices[dev_id],mongo_engine,dev_id, f'job_{dev_id}'],  trigger ='interval', seconds=5)
        return {"device": dev_id,
                "host": modbus_devices[dev_id].comm_params.host,
                "port": modbus_devices[dev_id].comm_params.port,
                "connection_status": modbus_devices[dev_id].connected,
                "scheduler_running": scheduler.running,
                "job_count": len(scheduler.get_jobs())
            }
    
    return {"msg": f'Failed to connect Connect call failed ({modbus_devices[dev_id].comm_params.host}:{modbus_devices[dev_id].comm_params.port})'}
   


@router.post("/device/{dev_id}/modbus/disconnect")
def disconnect_device(dev_id):
     if not modbus_devices[dev_id].connected:
          return

     modbus_devices[dev_id].close()
     scheduler.remove_job(job_id=f'job_{dev_id}')
     return {
        "scheduler_running": scheduler.running,
        "job_count": len(scheduler.get_jobs())
     }

@router.post("/device")
async def create_device(pool: PGPool, device: Device):
     dev_id = await create(pool=pool, device=device)
     return {"dev_id": dev_id}




@router.delete("/device/{dev_id}")
async def delete_device(pool: PGPool, dev_id: int):
    result = await delete(pool=pool, dev_id=dev_id)
    if result is None:
        return {"msg": "Device not found"}
    
    return {"dev_id": dev_id}


def on_message(client, userdata, message):
    topic = message.topic
    payload = message.payload.decode()
    print(f"Topic: {topic}, Message: {payload}")

@router.post("/device/{dev_id}/mqqt/connect")
def connect_mqqt_device(dev_id: int):
   
    mqqt_clients[dev_id] = Client()
    mqqt_clients[dev_id].on_message = on_message
    code = mqqt_clients[dev_id].connect(MQTT_BROKER, int(MQTT_PORT))
    mqqt_clients[dev_id].loop_start()

    return {"device": dev_id,
                "host": MQTT_BROKER,
                "port": MQTT_PORT,
                "status": code
            }



@router.post("/device/{dev_id}/subscribe/{topic}")
def subscribe_to_topic(dev_id:int, topic: str):
    try:
        mqqt_clients[dev_id].subscribe(f"devices/{dev_id}/{topic}")
      
        return {"status": "Successfully subscribed", "topic": topic}
    except Exception as e:
        return {"status": "Error subscribing", "error": str(e)}
    

@router.post("/device/{dev_id}/unsubscribe/{topic}")
def unsubscribe_to_topic(dev_id:int, topic: str):
    try:
        mqqt_clients[dev_id].unsubscribe(f"devices/{dev_id}/{topic}")
      
        return {"status": "Successfully unsubscribed", "topic": topic}
    except Exception as e:
        return {"status": "Error subscribing", "error": str(e)}