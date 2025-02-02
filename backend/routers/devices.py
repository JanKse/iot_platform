from fastapi import APIRouter
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from ..dependencies import PGPool, mongo_engine
from ..crud.devices import (
     get_divace_by_id,
     create,
     delete,
     get_measurement,
     get_device_protocol_settings
     )

from..device_manager.device_manager import DeviceManager, DeviceConfig




router = APIRouter()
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
            

@router.get("/device/active/")
def get_status():
    return device_manager.get_devices()


@router.post("/device/{dev_id}/connect")
async def connect_device(pool: PGPool, dev_id: str):

    """
    mqqt "30e489c1-7c16-488a-a550-1c119c901162"
    modbus ""6413fcca-98f5-47cc-a98c-64aea3d17922""
    modbus "e859b43f-0a06-49ad-aada-8a9563bac99c"
    """
    r = await get_divace_by_id(pool, dev_id)
    
    if r is None:
         return {"msg": "Device not found"}
    
    connection_params = dict(await get_device_protocol_settings(pool, r["id"], r["protocol_type"]))
    if connection_params.get("host", None) is not None:
        connection_params["host"] = str(connection_params["host"])

    device = DeviceConfig(
        dev_id=str(r["id"]),
        description=r["description"],
        protocol_type=r["protocol_type"],
        connection_params=connection_params
    )
    

    device_manager.add_device(device)
    r = await device_manager.connect_device(dev_id)

    if not r:
        return None
    
    
    return {
        "dev_id": device.dev_id,
        "description": device.description,
        "protocol_type": device.protocol_type,
        "connection_params": connection_params
    }
    
    
    
@router.post("/device/{dev_id}/disconnect")
async def disconnect_device(dev_id:str):
    await device_manager.disconnect_device(dev_id=dev_id)
           

# @router.post("/device")
# async def create_device(pool: PGPool, device: Device):
#      dev_id = await create(pool=pool, device=device)
#      return {"dev_id": dev_id}




@router.delete("/device/{dev_id}")
async def delete_device(pool: PGPool, dev_id: int):
    result = await delete(pool=pool, dev_id=dev_id)
    if result is None:
        return {"msg": "Device not found"}
    
    return {"dev_id": dev_id}

