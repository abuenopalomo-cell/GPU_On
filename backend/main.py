from __future__ import annotations
import base64, binascii, os, platform, secrets, time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from backend.memory import VirtualMemory
from backend.schemas import AllocateRequest,FreeRequest,ComputeRequest,MemoryWriteRequest,MemoryReadRequest,MatrixMultiplyRequest
from backend.core.native import NativeEngine

APP_VERSION="0.3.0"
MAX_MIB=int(os.getenv("GPU_ON_MEMORY_MIB","4096"))
DATA_DIR=Path(os.getenv("GPU_ON_DATA_DIR","./data"))
MEMORY_FILE=os.getenv("GPU_ON_MEMORY_FILE",str(DATA_DIR/"virtual_memory.bin"))
API_TOKEN=os.getenv("GPU_ON_API_TOKEN","")
ALLOW_OPEN=os.getenv("GPU_ON_ALLOW_OPEN_API","false").lower()=="true"
memory=VirtualMemory(MEMORY_FILE,MAX_MIB)
engine:Optional[NativeEngine]=None

@asynccontextmanager
async def lifespan(app:FastAPI):
    global engine
    try: engine=NativeEngine()
    except RuntimeError: engine=None
    yield
    engine=None

app=FastAPI(title="GPU_On API",version=APP_VERSION,description="Motor híbrido experimental: CPU local y benchmarks GPU por lotes en Kaggle vía GitHub Actions.",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("GPU_ON_CORS_ORIGINS","http://localhost").split(","),allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["Authorization","Content-Type"])

def require_auth(authorization:str|None=Header(default=None)):
    if ALLOW_OPEN: return True
    if not API_TOKEN: raise HTTPException(status_code=503,detail="Configura GPU_ON_API_TOKEN o habilita explícitamente GPU_ON_ALLOW_OPEN_API.")
    if not authorization or not secrets.compare_digest(authorization,f"Bearer {API_TOKEN}"): raise HTTPException(status_code=401,detail="Token no válido.")
    return True

@app.get("/api/v1/health")
def health(): return {"status":"ok","version":APP_VERSION,"timestamp":time.time()}

@app.get("/api/v1/info",dependencies=[Depends(require_auth)])
def info(): return {"name":"GPU_On","version":APP_VERSION,"backend":"CPU software engine","physical_gpu_required":False,"gpu_execution":{"provider":"Kaggle","mode":"GitHub Actions batch benchmark","synchronous_api":False},"native_engine_loaded":engine is not None,"platform":platform.platform(),"memory":memory.info(),"memory_io_max_bytes":1024*1024}

@app.get("/api/v1/memory",dependencies=[Depends(require_auth)])
def memory_info(): return memory.info()

@app.post("/api/v1/memory/allocate",dependencies=[Depends(require_auth)])
def allocate(req:AllocateRequest):
    try: return {"ok":True,**memory.allocate(req.size_bytes)}
    except ValueError as exc: raise HTTPException(status_code=400,detail=str(exc))

@app.post("/api/v1/memory/free",dependencies=[Depends(require_auth)])
def free(req:FreeRequest):
    try: return {"ok":True,**memory.free(req.size_bytes)}
    except ValueError as exc: raise HTTPException(status_code=400,detail=str(exc))

@app.post("/api/v1/memory/write",dependencies=[Depends(require_auth)])
def memory_write(req:MemoryWriteRequest):
    try:
        data=base64.b64decode(req.data_base64,validate=True)
        return {"ok":True,**memory.write(req.offset_bytes,data)}
    except (ValueError,binascii.Error) as exc: raise HTTPException(status_code=400,detail=f"Escritura inválida: {exc}")

@app.post("/api/v1/memory/read",dependencies=[Depends(require_auth)])
def memory_read(req:MemoryReadRequest):
    try:
        data=memory.read(req.offset_bytes,req.length_bytes)
        return {"ok":True,"offset_bytes":req.offset_bytes,"length_bytes":len(data),"data_base64":base64.b64encode(data).decode("ascii")}
    except ValueError as exc: raise HTTPException(status_code=400,detail=str(exc))

@app.post("/api/v1/compute",dependencies=[Depends(require_auth)])
def compute(req:ComputeRequest):
    if engine is None: raise HTTPException(status_code=503,detail="Motor nativo no disponible. Compila el motor con scripts/build.sh.")
    started=time.perf_counter()
    try:
        if req.operation=="vector_add":
            if req.b is None: raise ValueError("La operación requiere el vector b.")
            result=engine.vector_add(req.a,req.b)
        elif req.operation=="vector_scale":
            if req.factor is None: raise ValueError("La operación requiere factor.")
            result=engine.vector_scale(req.a,req.factor)
        else:
            if req.b is None: raise ValueError("La operación requiere el vector b.")
            result=engine.dot(req.a,req.b)
    except ValueError as exc: raise HTTPException(status_code=400,detail=str(exc))
    return {"ok":True,"operation":req.operation,"result":result,"elements":len(req.a),"elapsed_ms":round((time.perf_counter()-started)*1000,3),"processor":"C++ CPU"}

@app.post("/api/v1/compute/matmul",dependencies=[Depends(require_auth)])
def matrix_multiply(req:MatrixMultiplyRequest):
    if engine is None: raise HTTPException(status_code=503,detail="Motor nativo no disponible. Compila el motor con scripts/build.sh.")
    rows,inner,cols=len(req.a),len(req.a[0]),len(req.b[0])
    if not inner or not cols or inner>256 or cols>256 or any(len(row)!=inner for row in req.a) or any(len(row)!=cols for row in req.b): raise HTTPException(status_code=400,detail="Las matrices deben ser rectangulares, no estar vacías y tener dimensiones máximas de 256.")
    if len(req.b)!=inner: raise HTTPException(status_code=400,detail="Dimensiones incompatibles: columnas de A deben coincidir con filas de B.")
    if rows*inner*cols>2_000_000: raise HTTPException(status_code=400,detail="La operación supera el límite de 2 millones de multiplicaciones.")
    started=time.perf_counter()
    result=engine.matrix_multiply(req.a,req.b)
    return {"ok":True,"operation":"matrix_multiply","result":result,"shape":[rows,cols],"elapsed_ms":round((time.perf_counter()-started)*1000,3),"processor":"C++ CPU"}
