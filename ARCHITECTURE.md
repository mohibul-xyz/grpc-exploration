# Architecture Documentation

## System Overview

This document provides detailed architectural information about the gRPC-Based Order & Payment Microservices System.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  React Frontend (TypeScript + Vite)                       │  │
│  │  - Order Form Component                                   │  │
│  │  - Order Result Component                                 │  │
│  │  - API Client (Fetch)                                     │  │
│  │  Port: 5173                                               │  │
│  └────────────────────────┬─────────────────────────────────┘  │
│                            │ HTTP/REST                           │
└────────────────────────────┼───────────────────────────────────┘
                             │
┌────────────────────────────┼───────────────────────────────────┐
│                    API GATEWAY LAYER                             │
│                            │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │  FastAPI Gateway                                          │  │
│  │  - REST Endpoints                                         │  │
│  │  - Request Validation (Pydantic)                          │  │
│  │  - REST ↔ gRPC Translation                               │  │
│  │  - CORS Handling                                          │  │
│  │  - Error Handling                                         │  │
│  │  Port: 8000                                               │  │
│  └────────────────────────┬─────────────────────────────────┘  │
│                            │ gRPC                                │
└────────────────────────────┼───────────────────────────────────┘
                             │
┌────────────────────────────┼───────────────────────────────────┐
│                  BUSINESS LOGIC LAYER                            │
│                            │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │  Order Service (gRPC Server)                              │  │
│  │  - Order Management                                       │  │
│  │  - State Machine (CREATED → PROCESSING → CONFIRMED/FAILED)│ │
│  │  - Payment Orchestration                                  │  │
│  │  - gRPC Client to Payment Service                         │  │
│  │  Port: 50051                                              │  │
│  └────────────┬───────────────────────────┬─────────────────┘  │
│               │                            │                     │
│               │ gRPC                       │ SQL                 │
│               │                            │                     │
│  ┌────────────▼─────────────────┐  ┌──────▼──────────────────┐ │
│  │  Payment Service             │  │  Order Database          │ │
│  │  (gRPC Server)               │  │  (PostgreSQL)            │ │
│  │  - Payment Processing        │  │  - orders table          │ │
│  │  - Random Success/Failure    │  │  Port: 5432              │ │
│  │  - Transaction Storage       │  └─────────────────────────┘ │
│  │  Port: 50052                 │                               │
│  └────────────┬─────────────────┘                               │
│               │ SQL                                              │
│               │                                                  │
│  ┌────────────▼─────────────────┐                               │
│  │  Payment Database            │                               │
│  │  (PostgreSQL)                │                               │
│  │  - payments table            │                               │
│  │  Port: 5433                  │                               │
│  └──────────────────────────────┘                               │
└──────────────────────────────────────────────────────────────────┘
```

## Design Patterns

### 1. Microservices Architecture

**Pattern**: Decompose application into loosely coupled services.

**Implementation**:
- **Order Service**: Manages order lifecycle
- **Payment Service**: Handles payment processing
- **API Gateway**: Single entry point for clients

**Benefits**:
- Independent deployment
- Technology diversity (could use different languages)
- Fault isolation
- Scalability

### 2. API Gateway Pattern

**Pattern**: Single entry point for all client requests.

**Implementation**: FastAPI service that:
- Exposes REST endpoints
- Routes requests to appropriate services
- Handles protocol translation (REST ↔ gRPC)
- Manages cross-cutting concerns (CORS, auth)

**Benefits**:
- Simplified client interface
- Protocol abstraction
- Centralized security
- Request aggregation capability

### 3. Database per Service

**Pattern**: Each service has its own database.

**Implementation**:
- Order Service → Order Database (PostgreSQL)
- Payment Service → Payment Database (PostgreSQL)

**Benefits**:
- Data isolation
- Independent schema evolution
- Service autonomy
- Prevents tight coupling

### 4. Orchestration Pattern

**Pattern**: Central service coordinates workflow.

**Implementation**: Order Service orchestrates:
1. Create order
2. Call Payment Service
3. Update order based on result

**Alternative**: Choreography (event-driven) - not implemented but mentioned in future enhancements

### 5. Service Layer Pattern

**Pattern**: Separate business logic from infrastructure.

**Implementation**:
- `server.py`: gRPC service layer
- `models.py`: Domain models
- `database.py`: Data access layer

## Communication Protocols

### REST (HTTP/JSON)

**Used for**: Frontend ↔ API Gateway

**Advantages**:
- Browser-friendly
- Human-readable
- Wide tooling support
- Easy debugging

**Endpoints**:
- `POST /api/orders`: Create order
- `GET /`: Health check

### gRPC (Protocol Buffers)

**Used for**: Internal service communication

**Advantages**:
- High performance (binary protocol)
- Strong typing
- Code generation
- Streaming support (not used in this project)

**Services**:
- `OrderService.CreateOrder`
- `PaymentService.ProcessPayment`

## Data Flow

### Order Creation Flow

```
1. User submits form
   ↓
2. Frontend sends POST /api/orders
   ↓
3. API Gateway validates request
   ↓
4. Gateway calls OrderService.CreateOrder (gRPC)
   ↓
5. Order Service:
   a. Creates order (status: CREATED)
   b. Updates status to PAYMENT_PROCESSING
   c. Calls PaymentService.ProcessPayment (gRPC)
   ↓
6. Payment Service:
   a. Simulates processing (1-2s delay)
   b. Randomly determines success/failure
   c. Stores payment record
   d. Returns result
   ↓
7. Order Service:
   a. Receives payment result
   b. Updates order status (CONFIRMED or FAILED)
   c. Returns order response
   ↓
8. API Gateway converts gRPC → JSON
   ↓
9. Frontend displays result
```

## State Management

### Order States

```
CREATED
   ↓
PAYMENT_PROCESSING
   ↓
   ├─→ CONFIRMED (payment success)
   └─→ FAILED (payment failure)
```

**State Transitions**:
- `CREATED`: Order created, payment not yet attempted
- `PAYMENT_PROCESSING`: Payment request sent to Payment Service
- `CONFIRMED`: Payment successful, order complete
- `FAILED`: Payment failed, order cannot be fulfilled

### Payment States

```
SUCCESS: Payment processed successfully
FAILED: Payment declined/failed
```

## Error Handling

### API Gateway

- **Validation errors**: 422 Unprocessable Entity
- **Service unavailable**: 503 Service Unavailable
- **Internal errors**: 500 Internal Server Error

### gRPC Services

- **Invalid request**: `INVALID_ARGUMENT`
- **Service error**: `INTERNAL`
- **Unavailable**: `UNAVAILABLE`

### Frontend

- Displays user-friendly error messages
- Handles network errors gracefully
- Shows loading states during processing

## Security Considerations

### Current Implementation

- No authentication (demo purposes)
- CORS enabled for specific origins
- Card numbers stored as last 4 digits only
- No real payment processing

### Production Recommendations

- Add JWT authentication
- Implement rate limiting
- Use HTTPS/TLS
- Encrypt sensitive data
- Add input sanitization
- Implement API keys for service-to-service
- Use mTLS for gRPC communication
- Add audit logging

## Scalability

### Horizontal Scaling

Each service can be scaled independently:

```yaml
# Example: Scale Order Service to 3 instances
docker-compose up --scale order-service=3
```

**Considerations**:
- Add load balancer (nginx, HAProxy)
- Implement service discovery (Consul, Eureka)
- Use connection pooling for databases

### Database Scaling

**Current**: Single PostgreSQL instance per service

**Future**:
- Read replicas for read-heavy operations
- Connection pooling (PgBouncer)
- Partitioning for large tables
- Caching layer (Redis)

## Monitoring and Observability

### Current Implementation

- Docker logs via `docker-compose logs`
- Database query logs

### Production Recommendations

**Metrics**:
- Prometheus for metrics collection
- Grafana for visualization
- Track: request rate, latency, error rate, saturation

**Logging**:
- Centralized logging (ELK stack, Loki)
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR

**Tracing**:
- Distributed tracing (Jaeger, Zipkin)
- Trace requests across services
- Identify bottlenecks

**Health Checks**:
- Liveness probes
- Readiness probes
- Database connection checks

## Technology Stack Rationale

### Frontend: React + Vite + TypeScript

**Why**:
- Modern, fast development experience
- Type safety with TypeScript
- Component-based architecture
- Large ecosystem

### API Gateway: FastAPI

**Why**:
- High performance (async/await)
- Automatic API documentation
- Type validation with Pydantic
- Easy integration with gRPC

### Services: Python + gRPC

**Why**:
- Rapid development
- Excellent gRPC support
- Rich ecosystem (SQLAlchemy, etc.)
- Easy to understand for learning

### Database: PostgreSQL

**Why**:
- ACID compliance
- Mature and reliable
- Rich feature set
- Good performance

### Containerization: Docker + Docker Compose

**Why**:
- Consistent environments
- Easy local development
- Simple orchestration
- Production-ready (with Kubernetes)

## Future Enhancements

### Event-Driven Architecture

Replace synchronous orchestration with events:

```
Order Service → OrderCreated event → Message Queue
                                          ↓
Payment Service subscribes → Processes payment
                                          ↓
                            PaymentCompleted event
                                          ↓
Order Service subscribes → Updates order
```

**Benefits**:
- Loose coupling
- Asynchronous processing
- Better scalability
- Resilience

### Circuit Breaker

Implement circuit breaker for Payment Service calls:

```python
from circuitbreaker import circuit

@circuit(failure_threshold=5, recovery_timeout=60)
def call_payment_service():
    # Call payment service
    pass
```

### Retry Mechanism

Add exponential backoff for transient failures:

```python
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(min=1, max=10), stop=stop_after_attempt(3))
def call_payment_service():
    # Call payment service
    pass
```

### API Versioning

Support multiple API versions:

```
/api/v1/orders
/api/v2/orders
```

### Caching

Add Redis for frequently accessed data:

```
Order details → Redis cache → Reduce database load
```

## Testing Strategy

### Unit Tests

- Test individual functions/methods
- Mock external dependencies
- Fast execution

### Integration Tests

- Test service interactions
- Use test databases
- Verify data flow

### End-to-End Tests

- Test complete user flows
- Use test environment
- Selenium/Playwright for UI

### Contract Tests

- Verify gRPC contracts
- Ensure backward compatibility
- Test proto definitions

## Deployment

### Development

```bash
docker-compose up --build
```

### Production (Kubernetes)

```yaml
# Example Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: order-service
  template:
    metadata:
      labels:
        app: order-service
    spec:
      containers:
      - name: order-service
        image: order-service:latest
        ports:
        - containerPort: 50051
```

## Conclusion

This architecture demonstrates key microservice patterns and provides a solid foundation for building distributed systems. The clear separation of concerns, use of appropriate protocols, and independent services make it scalable and maintainable.
