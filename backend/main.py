from fastapi import FastAPI
from contextlib import asynccontextmanager
from .routers import devices
from .dependencies import mongo_engine
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    devices.device_manager.start_scheduler()
    yield
    devices.device_manager.shutdown_scheduler()
    mongo_engine.close()
    print("shutdown")
    



app = FastAPI(lifespan=lifespan)


origins = [
    "http://127.0.0.1:8000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



app.include_router(devices.router)


