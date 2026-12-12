FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake python3 python3-venv python3-pip ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
RUN bash ./scripts/build.sh && python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt
ENV PATH="/opt/venv/bin:$PATH" PYTHONPATH=/app GPU_ON_HOST=0.0.0.0 GPU_ON_PORT=8000
ENV GPU_ON_DATA_DIR=/var/lib/gpu-on
VOLUME ["/var/lib/gpu-on"]
EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
