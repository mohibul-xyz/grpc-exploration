#!/bin/bash

# Stop script for the gRPC Microservices System

echo "🛑 Stopping gRPC-Based Order & Payment Microservices System"
echo "============================================================"
echo ""

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed."
    exit 1
fi

# Stop all services
echo "Stopping all services..."
docker-compose down

echo ""
echo "✅ All services stopped successfully!"
echo ""
echo "💡 To also remove database volumes, run:"
echo "   docker-compose down -v"
echo ""
