# Imagen para desplegar el Quiz de Área Bajo/Entre Curvas en el VPS (Easypanel).
FROM python:3.12-slim

# Evita archivos .pyc y activa logs sin buffer (mejor para contenedores)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1. Instalar dependencias primero (mejor cacheo de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Copiar el resto del proyecto
COPY . .

# 3. Generar el banco de preguntas dentro de la imagen (por si no se subió el JSON)
RUN python scripts/build_quiz_bank.py

# Easypanel inyecta el puerto en la variable PORT
ENV PORT=5000
EXPOSE 5000

# Servidor de producción
CMD ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:${PORT:-5000} --workers 2 --timeout 120"]
