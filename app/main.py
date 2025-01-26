from fastapi import FastAPI
from contextlib import asynccontextmanager
from .routers import devices


from .dependencies import mongo_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    devices.scheduler.init_scheduler()
    yield
    devices.scheduler.shutdown()
    mongo_engine.close()
    for device in devices.modbus_devices.values():
        device.close()
    for device in devices.mqqt_clients.values():
        device.disconnect()
    print("shutdown")
    



app = FastAPI(lifespan=lifespan)



app.include_router(devices.router)


