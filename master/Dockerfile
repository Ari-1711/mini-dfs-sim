FROM python:3.9-slim

WORKDIR /app

# Copy root requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy config and utils
COPY config.py .
COPY utils/ ./utils/

# Copy master files
COPY master/ ./master/

# Expose port
EXPOSE 8000

# Set environment
ENV PYTHONPATH=/app

CMD ["python", "master/master_server.py"]
