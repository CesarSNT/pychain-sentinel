# Imagen base de Python
FROM python:3.11-slim

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# Copiar requirements primero (optimización de caché)
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el proyecto
COPY . .

# Crear carpetas necesarias
RUN mkdir -p reports/output keys

# Exponer el puerto del dashboard Streamlit (comando por defecto de esta imagen)
EXPOSE 8501

# La misma imagen también sirve para levantar un nodo P2P individual
# (docker-compose.yml la reutiliza con `command: python node_ui/app.py`
# y variables de entorno HOST/PORT/WEB_PORT/PEERS distintas por nodo).
# Estos EXPOSE son documentación; el mapeo real de puertos lo define compose.
EXPOSE 5000 8000

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Comando para correr el dashboard
CMD ["python", "-m", "streamlit", "run", "dashboard.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]