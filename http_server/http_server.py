from modbus.mb_clients_manager import MbClientsManager
from motor.motor_asyncio import AsyncIOMotorClient
from asyncpg import create_pool,Pool

from constants import MONGO_CON_STRING,PG_DBNAME,PG_USER,PG_PASWWORD,PG_HOST,PG_PORT
import logging
from aiohttp import web
import os
import asyncio
import contextlib


class HttpServer():

    def __init__(self,http_host,http_port):
        
        self.site = None
        self.runner: web.AppRunner
        self.serving: asyncio.Future = asyncio.Future()
        self.http_host = http_host
        self.http_port = http_port
        self.web_path = os.path.join(os.path.dirname(__file__), "web")
        self.app = web.Application()
        self.app.add_routes(
            [
                web.post('/mbclient/connect/{dev_id}', self.connect_modbus_client),
                web.post('/mbclient/disconnect/{dev_id}', self.disconnect_modbus_client),
                web.get('/device/{dev_id}', self.get_device_info_by_id)
                # web.get('/mbclient/read',self.)
                
            ]
        )
        
        self.pool_params = {
            'host': PG_HOST,
            'port': PG_PORT,
            'user': PG_USER,
            'password': PG_PASWWORD,
            'database': PG_DBNAME
        }
        self.app_key_mongo_engine = web.AppKey("mongo_engine", AsyncIOMotorClient)
        self.app_key_pg_pool = web.AppKey("mongo_engine", Pool)
        self.app_key_mbclients = web.AppKey("modbus_client", MbClientsManager)
        self.modbusManager = None
        
        self.app.cleanup_ctx.append(self.init_engines)
        



    async def run_forever(self):
        """Start http server."""
        try:
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.http_host, self.http_port)
            await site.start()
        except Exception as exc:
            logging.error("Error starting http server, reason: {}", exc)
            raise exc
        logging.info("HTTP server started on (%s:%s)", self.http_host, self.http_port)
        with contextlib.suppress(asyncio.exceptions.CancelledError):
            await self.serving
        logging.info("HTTP server stopped")


    def __connect_mongo_engine(self,app):
        app[self.app_key_mongo_engine] = AsyncIOMotorClient(MONGO_CON_STRING)
        logging.info("Connect to MongoDB")

    def __disconnect_mongo_engine(self,app):
        app[self.app_key_mongo_engine].close()
        logging.info("Disconnect from MongoDB")

    async def __connect_pg_engine(self,app):
        app[self.app_key_pg_pool] = await create_pool(**self.pool_params)
        logging.info("Connect to PostgreSQL_DB")

    async def __disconnect_pg_engine(self,app):
        await app[self.app_key_pg_pool].close()
        logging.info("Disconnect from PostgreSQL_DB")

    def __init_mb_pool(self,app):
        
        app[self.app_key_mbclients] = MbClientsManager(mongo_db=app[self.app_key_mongo_engine],pg_db=app[self.app_key_pg_pool])
        logging.info("Init modbus clients")

    def __shotdown_mb_pool(self,app):
        logging.info("Shotdown mongo clients")

    async def init_engines(self,app):
        self.__connect_mongo_engine(app)
        await self.__connect_pg_engine(app)
        self.__init_mb_pool(app)
        yield
        self.__disconnect_mongo_engine(app)
        await self.__disconnect_pg_engine(app)
        self.__shotdown_mb_pool(app)

        
    async def get_device_info_by_id(self,request):
        
        dev_id = int(request.match_info.get('dev_id', 10))
        mb_manage = request.app[self.app_key_mbclients]
        r = await mb_manage.get_device_info_by_id(dev_id)

        if r is None:
            raise web.HTTPNotFound(text="Device doesnt exits")
          
        return web.Response(text=str(r))

    async def connect_modbus_client(self,request:web.Request):
        """Create modbus client and connect to known modbus server"""
        
        dev_id = request.match_info["dev_id"]
        mb_manager = request.app[self.app_key_mbclients]
        connected = await mb_manager.connect_mb_client(dev_id)

        if connected is None:
            raise web.HTTPNotFound(text="Device doesnt exits")
        
        if connected is False:
            raise web.HTTPNotFound(status=500, text="Something went wrong with modbus client")
        
        return web.Response(status=201,text=str(connected))

    async def disconnect_modbus_client(self,request:web.Request):
        """Disconnect modbus client from modbus server"""
        dev_id = request.match_info["dev_id"]
        mb_manager = request.app[self.app_key_mbclients]
        connected = mb_manager.disconnect_mb_client(dev_id)

        if connected is None:
            raise web.HTTPNotFound(text="Modbus server doesnt exits")
       
        return web.Response(text=str(connected))
        



