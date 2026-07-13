FROM python:3.13-slim

WORKDIR /app

# Copiamos e instalamos dependencias primero para optimizar la caché de capas de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos todo el código fuente del microservicio hacia el contenedor
COPY . .

# Comando por defecto para arrancar la aplicación
CMD ["python", "app.py"]