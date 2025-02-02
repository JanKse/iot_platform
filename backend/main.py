from fastapi import FastAPI
from contextlib import asynccontextmanager
from .routers import devices


from .dependencies import mongo_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    devices.device_manager.start_scheduler()
    yield
    devices.device_manager.shutdown_scheduler()
    mongo_engine.close()
    # for device in devices.modbus_devices.values():
    #     device.close()
    # devices.mqqt_client.disconnect()
    print("shutdown")
    



app = FastAPI(lifespan=lifespan)



app.include_router(devices.router)


