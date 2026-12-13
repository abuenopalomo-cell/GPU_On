# GPU_On v0.3.0

Motor de computación por software accesible mediante HTTP. Mantiene el motor nativo C++ sobre CPU y añade un flujo experimental de benchmarks GPU por lotes ejecutados en Kaggle mediante GitHub Actions.

## Novedades 0.3.0
- Mantiene las operaciones CPU de v0.2: suma, escalado, producto escalar y multiplicación de matrices.
- Añade un workflow manual para ejecutar multiplicaciones de matrices con PyTorch CUDA en una GPU de Kaggle.
- Compara CPU y GPU para tamaños 512, 1024 y 2048, comprueba la equivalencia numérica y genera `benchmark-results.json`.
- Descarga el resultado como artefacto de GitHub Actions.
- Expone en `/api/v1/info` que Kaggle funciona como ejecución por lotes, no como endpoint GPU síncrono.

## Alcance real y limitaciones
El endpoint REST `/api/v1/compute/matmul` continúa ejecutándose en el motor C++ sobre CPU. El workflow de Kaggle es una tarea remota por lotes que se inicia manualmente desde GitHub Actions. No convierte GitHub Actions en un servidor GPU permanente, no ofrece una GPU siempre conectada y no añade todavía despacho automático de peticiones HTTP a Kaggle. El arranque, la cola y la transferencia de datos pueden hacer que tareas pequeñas sean más lentas que la CPU local.

La memoria lógica de hasta 4096 MiB sigue respaldada por un archivo disperso: no es RAM física ni VRAM.

## Activar el benchmark de Kaggle
1. Crea un token API de Kaggle en la configuración de tu cuenta.
2. En GitHub, abre **Settings → Secrets and variables → Actions**.
3. Crea el secret `KAGGLE_API_TOKEN` con el token API. No lo escribas en el código ni en el chat.
4. Crea la variable de repositorio `KAGGLE_USERNAME` con tu nombre de usuario de Kaggle (no el nombre visible).
5. Abre **Actions → GPU_On Kaggle GPU benchmark → Run workflow**.
6. Al terminar, descarga el artefacto `gpu-on-kaggle-benchmark`, que contiene `benchmark-results.json`.

El workflow usa [Frederisk/kaggle-action](https://github.com/Frederisk/kaggle-action) con kernel privado y GPU activada. Kaggle puede exigir verificación de cuenta y la disponibilidad/cuota del acelerador depende de Kaggle. El workflow no se ejecuta en cada pull request y no publica el kernel.

## API
- GET /api/v1/health (público).
- GET /api/v1/info y GET /api/v1/memory (Bearer).
- POST /api/v1/memory/allocate y POST /api/v1/memory/free.
- POST /api/v1/memory/write y POST /api/v1/memory/read.
- POST /api/v1/compute: vector_add, vector_scale y dot.
- POST /api/v1/compute/matmul: multiplicación CPU.

## Ubuntu
```bash
sudo apt update && sudo apt install -y git build-essential cmake python3 python3-venv python3-pip
bash scripts/build.sh
bash scripts/start.sh
```

## Pruebas
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash scripts/build.sh
PYTHONPATH=. pytest -q
```

## Docker
```bash
docker build -t gpu-on:v0.3 .
docker run --rm -p 8000:8000 -e GPU_ON_API_TOKEN='CAMBIA_ESTE_TOKEN' -v gpu-on-data:/var/lib/gpu-on gpu-on:v0.3
```

Para despliegues accesibles desde Internet, usa HTTPS, autenticación, límites de recursos y un proxy inverso. No expongas Uvicorn directamente.
