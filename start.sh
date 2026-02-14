#!/bin/bash

# Quick start script for the gRPC Microservices System

echo "🚀 Starting gRPC-Based Order & Payment Microservices System"
echo "============================================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed. Please install it and try again."
    exit 1
fi

echo "✓ Docker is running"
echo "✓ Docker Compose is available"
echo ""

echo "📦 Building and starting all services..."
echo "This may take a few minutes on first run..."
echo ""

# Start all services
docker-compose up --build -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service status..."
docker-compose ps

echo ""
echo "============================================================"
echo "✅ System is ready!"
echo ""
echo "📱 Access the application:"
echo "   Frontend:    http://localhost:5173"
echo "   API Gateway: http://localhost:8000"
echo "   API Docs:    http://localhost:8000/docs"
echo ""
echo "📊 View logs:"
echo "   All services:      docker-compose logs -f"
echo "   Specific service:  docker-compose logs -f <service-name>"
echo ""
echo "🛑 Stop the system:"
echo "   docker-compose down"
echo ""
echo "🗑️  Stop and remove data:"
echo "   docker-compose down -v"
echo "============================================================"
