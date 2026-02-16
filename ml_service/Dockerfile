# Use Python 3.11 slim image
FROM python:3.11-slim

# Install system dependencies needed by LightGBM
RUN apt-get update && apt-get install -y \
    build-essential \
    libgomp1 \
 && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first to leverage cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy ML service code and model
COPY ml_service.py .
COPY fraud_lgbm.txt .

# Expose FastAPI port
EXPOSE 8000

# Run FastAPI with uvicorn
CMD ["uvicorn", "ml_service:app", "--host", "0.0.0.0", "--port", "8000"]
