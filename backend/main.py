from __future__ import annotations
import os
import platform
import secrets
import time
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware

from backend.memory import VirtualMemory
from backend.schemas import AllocateRequest, FreeRequest, ComputeRequest
from backend.core.native import NativeEngine

APP_VERSION = "0.1.0"
MAX_MIB = int(os.getenv("GPU_ON_MEMORY_MIB", "4096"))
DATA_DIR = Path(os.getenv("GPU_ON_DATA_DIR", "./data"))
MEMORY_FILE = os.getenv("GPU_ON_MEMORY_FILE", str(DATA_DIR / "virtual_memory.bin"))
API_TOKEN = os.getenv("GPU_ON_API_TOKEN", "")
ALLOW_OPEN = os.getenv("GPU_ON_ALLOW_OPEN_API", "false").lower() == "true"

app = FastAPI(title="GPU_On API", version=APP_VERSION, description="Software compute engine with file-backed logical memory.")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("GPU_ON_CORS_ORIGINS", "http://localhost").split(","), allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])

memory = VirtualMemory(MEMORY_FILE, MAX_MIB)
engine: Optional[NativeEngine] = None

@app.on_event("startup")
def startup():
    global engine
    try:
        engine = NativeEngine()
    except RuntimeError:
        engine = None

def require_auth(authorization: str | None = Header(default=None)):
    if ALLOW_OPEN:
        return True
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="Configura GPU_ON_API_TOKEN o habilita explícitamente GPU_ON_ALLOW_OPEN_API.")
    expected = f"Bearer {API_TOKEN}"
    if not authorization or not secrets.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Token no válido.")
    return True

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": APP_VERSION, "timestamp": time.time()}

@app.get("/api/v1/info", dependencies=[Depends(require_auth)])
def info():
    return {"name": "GPU_On", "version": APP_VERSION, "backend": "CPU software engine", "physical_gpu_required": False, "native_engine_loaded": engine is not None, "platform": platform.platform(), "memory": memory.info()}

@app.get("/api/v1/memory", dependencies=[Depends(require_auth)])
def memory_info():
    return memory.info()

@app.post("/api/v1/memory/allocate", dependencies=[Depends(require_auth)])
def allocate(req: AllocateRequest):
    try:
        return {"ok": True, **memory.allocate(req.size_bytes)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/v1/memory/free", dependencies=[Depends(require_auth)])
def free(req: FreeRequest):
    try:
        return {"ok": True, **memory.free(req.size_bytes)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/v1/compute", dependencies=[Depends(require_auth)])
def compute(req: ComputeRequest):
    if engine is None:
        raise HTTPException(status_code=503, detail="Motor nativo no disponible. Compila backend/core con scripts/build.sh.")
    started = time.perf_counter()
    try:
        if req.operation == "vector_add":
            if req.b is None: raise ValueError("La operación requiere el vector b.")
            result = engine.vector_add(req.a, req.b)
        elif req.operation == "vector_scale":
            if req.factor is None: raise ValueError("La operación requiere factor.")
            result = engine.vector_scale(req.a, req.factor)
        else:
            if req.b is None: raise ValueError("La operación requiere el vector b.")
            result = engine.dot(req.a, req.b)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"ok": True, "operation": req.operation, "result": result, "elements": len(req.a), "elapsed_ms": round((time.perf_counter() - started) * 1000, 3), "processor": "C++ CPU"}
