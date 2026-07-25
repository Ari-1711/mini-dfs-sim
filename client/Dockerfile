FROM python:3.9-slim

WORKDIR /app

# Copy root requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy config and utils
COPY config.py .
COPY utils/ ./utils/

# Copy client files
COPY client/ ./client/

# Set environment
ENV PYTHONPATH=/app

# Default command just keeps container alive for interactive use
CMD ["tail", "-f", "/dev/null"]
