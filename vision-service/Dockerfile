FROM python:3.11-slim

WORKDIR /app

# Dependencias mínimas para opencv-python-headless
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgl1 \
  && rm -rf /var/lib/apt/lists/*

# Copiamos requirements primero
COPY requirements.txt .

RUN pip install --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# Copiamos la app
COPY app.py .
COPY analyzer ./analyzer

# Preparamos carpetas de salida
RUN mkdir -p /app/output /app/tmp \
 && useradd --create-home --shell /bin/bash appuser \
 && chown -R appuser:appuser /app

USER appuser

EXPOSE 5000

CMD ["python", "app.py"]