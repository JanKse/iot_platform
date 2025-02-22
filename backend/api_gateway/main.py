from fastapi import FastAPI,HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
import uvicorn

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     devices.device_manager.start_scheduler()
#     yield
#     devices.device_manager.shutdown_scheduler()
#     mongo_engine.close()
#     print("shutdown")






app = FastAPI(title="API Gateway")


origins = [
    "http://127.0.0.1:8000",
    "http://localhost:5173",
]


SERVICES = {
    "devices": "http://127.0.0.1:8001",
    "modbus": "http://127.0.0.1:8002",
    "mqtt": "http://127.0.0.1:8003",
}

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



async def forward_request(target_url: str, request, headers, body):
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
                params=request.query_params,
                timeout=30.0
            )
            return response
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail=f"Chyba služby: {str(exc)}")


async def gateway(service: str, request: Request, path: str=''):
    # Kontrola, či požadovaná služba existuje
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail=f"Služba '{service}' neexistuje")
    
    # Získanie URL cieľovej služby
    target_url = f"{SERVICES[service]}{path}"
    
    # Získanie tela požiadavky (ak existuje)
    body = await request.body()   
    # Získanie všetkých hlavičiek
    headers = dict(request.headers)
    
    # Odstránenie host hlavičky, aby sme predišli konfliktom
    headers.pop("host", None)


    response = await forward_request(target_url=target_url, request=request, headers=headers, body=body)
    
    return JSONResponse(status_code=response.status_code, content=response.json())
    


@app.get("/")
async def root():
    return {"message": "API Gateway je aktívny", "services": list(SERVICES.keys())}


@app.get("/{service}/{path:path}")
async def gateway_get(service: str, request: Request, path: str):
    return await gateway(service,request,path)

@app.post("/{service}/{path:path}")
async def gateway_post(service: str, request: Request, path: str):
    return await gateway(service,request,path)

@app.delete("/{service}/{path:path}")
async def gateway_delete(service: str, request: Request, path: str):
    return await gateway(service,request,path)

@app.put("/{service}/{path:path}")
async def gateway_put(service: str, request: Request, path: str):
    return await gateway(service,request,path)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)