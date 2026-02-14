FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY order-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate Python code
COPY protos /app/protos
RUN mkdir -p /app/generated && \
    python -m grpc_tools.protoc \
    -I/app/protos \
    --python_out=/app/generated \
    --grpc_python_out=/app/generated \
    /app/protos/order.proto /app/protos/payment.proto

# Copy application code
COPY order-service/ .

# Expose gRPC port
EXPOSE 50051

# Run the server
CMD ["python", "server.py"]
