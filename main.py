from http_server.http_server import HttpServer
import asyncio
import logging

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)



async def run_async_http():
    

    task = HttpServer("127.0.0.1","8080")
    await task.run_forever()


if __name__ == "__main__":
    asyncio.run(run_async_http())