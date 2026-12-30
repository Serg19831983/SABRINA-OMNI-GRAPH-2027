FROM nvidia/cuda:12.6.0-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    CUDA_VISIBLE_DEVICES=0 \
    PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
    OLLAMA_FLASH_ATTENTION=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 python3-pip git curl sqlite3 libsqlite3-dev && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
RUN pip3 install --no-cache-dir --upgrade pip && \
    pip3 install --no-cache-dir torch torchvision torchaudio --index-url https://pytorch.org && \
    if [ -f requirements.txt ]; then pip3 install --no-cache-dir -r requirements.txt; fi
EXPOSE 5050
CMD ["python3", "omni_graph.py"]