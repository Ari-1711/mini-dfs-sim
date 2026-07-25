FROM python:3.9-slim

WORKDIR /app

# Copy root requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy config and utils
COPY config.py .
COPY utils/ ./utils/

# Copy storage node files
COPY storage_node/ ./storage_node/

# Set environment
ENV PYTHONPATH=/app

# Port will be overridden by docker-compose, but expose a default
EXPOSE 8001

CMD ["python", "storage_node/node_server.py"]
