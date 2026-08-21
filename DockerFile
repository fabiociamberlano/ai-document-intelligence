FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV HF_HOME=/models/huggingface

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install \
    --upgrade pip \
    && pip install \
    --no-cache-dir \
    -r requirements.txt

COPY . .

CMD [
    "fastapi",
    "run",
    "app/main.py",
    "--host",
    "0.0.0.0",
    "--port",
    "8000"
]