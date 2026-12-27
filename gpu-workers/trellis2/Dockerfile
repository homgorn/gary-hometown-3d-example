FROM nvidia/cuda:12.4.1-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TRELLIS_MODEL_ID=microsoft/TRELLIS.2-4B

RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-pip python3-dev git libgl1 libglib2.0-0 build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Clone & build Microsoft TRELLIS.2 (MIT License, requires 24GB+ VRAM GPU: A40/L40S/A100/H100)
RUN git clone --depth 1 --recursive https://github.com/microsoft/TRELLIS.2.git /opt/trellis2 \
    && cd /opt/trellis2 && bash setup.sh || echo "Review CUDA arch flags on target RunPod GPU"

ENV PYTHONPATH="/opt/trellis2:${PYTHONPATH}"
COPY handler.py .

CMD ["python3", "handler.py"]
