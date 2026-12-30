FROM python:3.11-slim

WORKDIR /app

# Install minimal system dependencies for OpenCV/Git/networking
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Hugging Face Spaces non-root user compatibility (UID 1000)
ENV HOME=/tmp \
    HF_HOME=/tmp/hf_cache \
    MPLCONFIGDIR=/tmp/matplotlib \
    PYTHONUNBUFFERED=1

RUN mkdir -p /app/repo_cache /app/data /app/static/assets/powerbi \
    && chmod -R 777 /app/repo_cache /app/data /app/static/assets/powerbi

EXPOSE 7860

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
