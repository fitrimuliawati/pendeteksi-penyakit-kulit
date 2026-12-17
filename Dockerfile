FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Cache directory for Hugging Face models (writable on HF Spaces)
ENV HF_HOME=/tmp/huggingface
ENV PYTHONUNBUFFERED=1
ENV PYTHONUTF8=1

COPY requirements.txt .
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu \
    torch \
    flask \
    gunicorn \
    transformers \
    pillow \
    pillow-jxl-plugin \
    huggingface-hub

COPY . .

RUN mkdir -p static/data && chmod -R 777 static/data /tmp

# Hugging Face Spaces default port is 7860
EXPOSE 7860

CMD ["gunicorn", "-b", "0.0.0.0:7860", "--workers", "1", "--threads", "2", "--timeout", "180", "app:app"]
