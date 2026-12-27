FROM nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DA3_MODEL_ID=depth-anything/DA3NESTED-GIANT-LARGE

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-pip git ffmpeg libgl1 libglib2.0-0 build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt \
    && pip3 install --no-cache-dir git+https://github.com/ByteDance-Seed/Depth-Anything-3.git \
    && pip3 install --no-cache-dir gsplat || echo "Optional gsplat refinement requires matching CUDA arch"

COPY handler.py .

CMD ["python3", "handler.py"]
