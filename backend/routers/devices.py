from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from ..dependencies import PGPool, mongo_engine
from ..crud.devices import (
     get_divace_by_id,
     create,
     delete,
     get_measurement,
     get_device_protocol_settings,
     update_status
     )
from ..model.model import PGDeviceConfig
from..device_manager.device_manager import DeviceManager
from pydantic import UUID4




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
async def connect_device(pool: PGPool, dev_id: UUID4) -> PGDeviceConfig:

    """
    mqqt "30e489c1-7c16-488a-a550-1c119c901162"
    modbus ""6413fcca-98f5-47cc-a98c-64aea3d17922""
    modbus "e859b43f-0a06-49ad-aada-8a9563bac99c"
    """
    r = await get_divace_by_id(pool, str(dev_id))
    
    if r is None:
         raise HTTPException(status_code=404, detail="Device not found")
    
    connection_params = dict(await get_device_protocol_settings(pool, r["id"], r["protocol_type"]))
    if connection_params.get("host", None) is not None:
        connection_params["host"] = str(connection_params["host"])

    device = PGDeviceConfig(
        id=r["id"],
        description=str(r["description"]),
        protocol_type=r["protocol_type"],
        connection_params=connection_params,
        status = r["last_status"]
    )
    

    device_manager.add_device(device)
    r = await device_manager.connect_device(pool, device.id)

    if device is None:
        raise HTTPException(status_code=404, detail="Somethings went wrong during connection")
    
    
    return device
    
    
    
@router.post("/device/{dev_id}/disconnect")
async def disconnect_device(pool: PGPool, dev_id: UUID4) -> PGDeviceConfig:
    device = await device_manager.disconnect_device(pool, id=dev_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Active device not found")
    return device
           

@router.post("/device")
async def create_device(pool: PGPool, device: PGDeviceConfig):
     dev_id = await create(pool=pool, device=device)
     return {"dev_id": dev_id}



@router.delete("/device/{dev_id}")
async def delete_device(pool: PGPool, dev_id: int):
    result = await delete(pool=pool, dev_id=dev_id)
    if result is None:
        return {"msg": "Device not found"}
    
    return {"dev_id": dev_id}

@router.put("/status/{dev_id}/{status}")
async def update_dev_status(pool: PGPool, dev_id: str, status: int):
    return await update_status(pool, dev_id, status)