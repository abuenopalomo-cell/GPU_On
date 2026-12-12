# GPU_On v0.1

Motor de computación por software accesible mediante HTTP. No requiere GPU física: las operaciones iniciales se ejecutan en CPU mediante una biblioteca C++.

## Alcance real
- Suma de vectores, escalado y producto escalar en C++.
- API FastAPI con autenticación Bearer.
- Reserva lógica mediante archivo disperso, hasta 4096 MiB por instancia.
- Cliente CLI, pruebas, GitHub Actions y Docker para Ubuntu 24.04.

La reserva de 4096 MiB no equivale a RAM física ni garantiza bloques físicos en disco. `truncate()` crea una reserva lógica; esta versión todavía no implementa lectura/escritura de VRAM ni aceleración GPU. GitHub Actions compila y prueba el proyecto, pero no es un servidor persistente para la API.

## Ubuntu 24.04
```bash
sudo apt update && sudo apt install -y git build-essential cmake python3 python3-venv python3-pip
chmod +x scripts/*.sh client/gpu_on.py
./scripts/build.sh
./scripts/start.sh
```
`start.sh` crea un token si no se ha configurado `GPU_ON_API_TOKEN` y lo muestra en terminal. La API escucha por defecto en `127.0.0.1:8000`; abre `/docs` localmente.

## Cliente
```bash
export GPU_ON_API_TOKEN='TOKEN_MOSTRADO_POR_START'
export GPU_ON_URL='http://127.0.0.1:8000'
python3 client/gpu_on.py info
python3 client/gpu_on.py memory
python3 client/gpu_on.py add 1 2 3 --b 10 20 30
python3 client/gpu_on.py scale 2 4 6 --factor 3
python3 client/gpu_on.py dot 1 2 3 --b 4 5 6
python3 client/gpu_on.py alloc 64
python3 client/gpu_on.py free --mib 64
```

## Pruebas
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./scripts/build.sh
PYTHONPATH=. pytest -q
```

## Docker
```bash
docker build -t gpu-on:v0.1 .
docker run --rm -p 8000:8000 -e GPU_ON_API_TOKEN='CAMBIA_ESTE_TOKEN' -v gpu-on-data:/var/lib/gpu-on gpu-on:v0.1
```

Para despliegue público, usa HTTPS, autenticación y límites de recursos. No expongas Uvicorn directamente a Internet.
