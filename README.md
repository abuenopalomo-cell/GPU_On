# GPU_On v0.2.0

Motor de computación por software accesible mediante HTTP. No requiere GPU física: todas las operaciones se ejecutan en CPU mediante una biblioteca C++.

## Novedades
- Multiplicación de matrices en C++.
- Lectura y escritura de bloques en memoria respaldada por archivo.
- API con autenticación Bearer.
- Transferencias limitadas a 1 MiB por petición.
- Ciclo de vida FastAPI mediante lifespan.

## Alcance real
Suma de vectores, escalado, producto escalar y multiplicación de matrices en C++ sobre CPU. La reserva lógica de hasta 4096 MiB usa un archivo disperso: los bloques escritos se guardan en ese archivo, pero esto no es VRAM ni RAM física. No proporciona aceleración GPU ni alojamiento cloud persistente.

## API
- GET /api/v1/health (público).
- GET /api/v1/info y GET /api/v1/memory (Bearer).
- POST /api/v1/memory/allocate y POST /api/v1/memory/free.
- POST /api/v1/memory/write: offset_bytes y data_base64.
- POST /api/v1/memory/read: offset_bytes y length_bytes; devuelve data_base64.
- POST /api/v1/compute: vector_add, vector_scale y dot.
- POST /api/v1/compute/matmul: matrices a y b.
Las matrices tienen un máximo de 256 filas por entrada y 2 millones de multiplicaciones por petición.

## Ubuntu
    sudo apt update && sudo apt install -y git build-essential cmake python3 python3-venv python3-pip
    chmod +x scripts/*.sh client/gpu_on.py
    ./scripts/build.sh
    ./scripts/start.sh

## Pruebas
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    ./scripts/build.sh
    PYTHONPATH=. pytest -q

## Docker
    docker build -t gpu-on:v0.2 .
    docker run --rm -p 8000:8000 -e GPU_ON_API_TOKEN='CAMBIA_ESTE_TOKEN' -v gpu-on-data:/var/lib/gpu-on gpu-on:v0.2

Para despliegues accesibles desde Internet, usa HTTPS, autenticación, límites de recursos y un proxy inverso. No expongas Uvicorn directamente.
