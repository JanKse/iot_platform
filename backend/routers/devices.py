from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from ..dependencies import PGPool, mongo_engine
from ..crud.devices import (
     get_divace_by_id,
     get_all_devices,
     get_device_data,
     create,
     delete,
     get_measurement,
     update_status
     )
from ..model.model import PGDeviceConfig
from..device_manager.device_manager import DeviceManager
from pydantic import UUID4





router = APIRouter()
device_manager = DeviceManager()

@router.get("/device/{dev_id}")
async def device_info_by_id(pool: PGPool, dev_id: str):
    device_data = await get_device_data(pool,mongo_engine ,str(dev_id))
    
    if device_data is None:
         raise HTTPException(status_code=404, detail="Device not found")
    
    return device_data
            

# @router.post("/device")
# async def create_device(pool: PGPool, device: PGDeviceConfig):
#      dev_id = await create(pool=pool, device=device)
#      if dev_id is None:
#          raise HTTPException(status_code=400, detail="Device not created")
#      return device


@router.get("/devices")
async def get_registrated_devices(pool: PGPool) -> list[PGDeviceConfig]:
    return await get_all_devices(pool=pool)
    

@router.put("/device/{dev_id}")
async def update_device(pool: PGPool, dev_id: UUID4, device: PGDeviceConfig):
    if dev_id in device_manager.get_devices():
       raise HTTPException(status_code=403, detail="Device is connected now") 
    
    # await update_device(pool, device)
    

@router.get("/devices/active/")
def get_status() -> dict[UUID4,PGDeviceConfig]:
    """
    Get list of active devices
    """
    return device_manager.get_devices()


@router.post("/device/{dev_id}/connect")
async def connect_device(pool: PGPool, dev_id: UUID4) -> PGDeviceConfig:

    """
    mqqt "30e489c1-7c16-488a-a550-1c119c901162"
    modbus ""6413fcca-98f5-47cc-a98c-64aea3d17922""
    modbus "e859b43f-0a06-49ad-aada-8a9563bac99c"
    """
    device = await get_divace_by_id(pool, str(dev_id))
    
    if device is None:
         raise HTTPException(status_code=404, detail="Device not found")
    
    
    device_manager.add_device(device)
    connected = await device_manager.connect_device(pool, device.id)

    if connected is False:
        raise HTTPException(status_code=404, detail="Somethings went wrong during connection")
    
    
    return device
    
    
    
@router.post("/device/{dev_id}/disconnect")
async def disconnect_device(pool: PGPool, dev_id: UUID4) -> PGDeviceConfig:
    """
    Disconnect device by ID
    """
    device = await device_manager.disconnect_device(pool, id=dev_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Active device not found")
    return device
           

@router.get("/device/{dev_id}/{measurement}")
async def read_measurement(dev_id: UUID4, measurement: str):
    result = await get_measurement(mongo_engine=mongo_engine, dev_id=str(dev_id), measurement=measurement)
    return JSONResponse(content=jsonable_encoder(result))




# @router.delete("/device/{dev_id}")
# async def delete_device(pool: PGPool, dev_id: int):
#     result = await delete(pool=pool, dev_id=dev_id)
#     if result is None:
#         return {"msg": "Device not found"}
    
#     return {"dev_id": dev_id}

