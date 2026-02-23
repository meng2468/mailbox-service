FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py .
CMD ["python", "-m", "uvicorn", "server:app", "--host", "0.0.0.0", "--port", "5000", "--log-level", "info"]
