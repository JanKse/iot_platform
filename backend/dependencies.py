from asyncpg import create_pool,Pool
from typing import Annotated
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorClient
from .constants import MONGO_CON_STRING,PG_DBNAME,PG_USER,PG_PASWWORD,PG_HOST,PG_PORT

async def postgres_pool():
    pool_params = {
            'host': PG_HOST,
            'port': PG_PORT,
            'user': PG_USER,
            'password': PG_PASWWORD,
            'database': PG_DBNAME
        }
    pool = await create_pool(**pool_params)
    try:
        yield pool
    finally:
        await pool.close()



mongo_engine: AsyncIOMotorClient = AsyncIOMotorClient(MONGO_CON_STRING)

PGPool = Annotated[Pool, Depends(postgres_pool)]




