FROM python:3.11-slim
WORKDIR /app
RUN mkdir -p /app/uploads

# Sin esto Python guarda lo que imprime en un buffer cuando no escribe a una
# terminal — que es siempre, dentro de un contenedor. Los mensajes del arranque
# quedaban atrapados y no aparecían en 'docker logs'.
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]