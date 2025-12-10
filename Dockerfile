FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app

# Expose port
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV MONGO_URI=<REDACTED_MONGODB_URI>
ENV MASTER_DB=master_db
ENV JWT_SECRET=<REDACTED_JWT_SECRET>
ENV JWT_ALGORITHM=HS256
ENV ACCESS_TOKEN_EXPIRES_MINUTES=60

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
