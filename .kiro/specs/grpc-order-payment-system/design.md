# Design Document: gRPC Order & Payment Microservices System

## Overview

This system implements a distributed e-commerce backend using microservice architecture. The system consists of three independent services: an API Gateway (FastAPI), an Order Service (gRPC), and a Payment Service (gRPC). A React frontend communicates with the API Gateway via REST, while internal services communicate exclusively via gRPC.

The architecture follows the API Gateway pattern where the gateway serves as the single entry point for external clients, translating REST requests to gRPC calls. The Order Service acts as an orchestrator, managing the order lifecycle and coordinating with the Payment Service to process payments.

## Architecture

### System Components

```
┌─────────────┐
│   React     │
│  Frontend   │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│     API     │
│   Gateway   │
│  (FastAPI)  │
└──────┬──────┘
       │ gRPC
       ▼
┌─────────────┐      gRPC      ┌─────────────┐
│    Order    │◄──────────────►│   Payment   │
│   Service   │                │   Service   │
└──────┬──────┘                └──────┬──────┘
       │                              │
       ▼                              ▼
┌─────────────┐                ┌─────────────┐
│   Order     │                │  Payment    │
│  Database   │                │  Database   │
└─────────────┘                └─────────────┘
```

### Communication Flow

1. Frontend → API Gateway: HTTP POST with order data
2. API Gateway → Order Service: gRPC CreateOrder call
3. Order Service → Payment Service: gRPC ProcessPayment call
4. Payment Service → Order Service: gRPC response with payment status
5. Order Service → API Gateway: gRPC response with order status
6. API Gateway → Frontend: HTTP JSON response with confirmation

### Technology Stack

- **Frontend**: React with fetch API for HTTP requests
- **API Gateway**: FastAPI (Python) with grpcio for gRPC client
- **Order Service**: Python with grpcio for gRPC server and client
- **Payment Service**: Python with grpcio for gRPC server
- **Protocol Buffers**: For gRPC service definitions
- **Data Storage**: In-memory dictionaries (can be replaced with databases)

## Components and Interfaces

### 1. Frontend Component (React)

**Responsibilities:**
- Render order form with input fields
- Collect user input (name, amount, card details)
- Submit order to API Gateway
- Display order confirmation or failure message

**Interface:**
```typescript
// Order submission
POST /api/orders
Request Body: {
  name: string,
  amount: number,
  card_number: string,
  expiry: string,
  cvv: string
}

Response: {
  success: boolean,
  order_id: string,
  message: string
}
```

### 2. API Gateway Service (FastAPI)

**Responsibilities:**
- Expose REST endpoints to frontend
- Validate request structure
- Translate HTTP requests to gRPC calls
- Translate gRPC responses to HTTP responses
- Handle connection errors and timeouts

**REST Endpoints:**
```python
POST /api/orders
- Accepts JSON order data
- Returns JSON response with order status
```

**gRPC Client Interface:**
```protobuf
service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
}

message CreateOrderRequest {
  string customer_name = 1;
  double amount = 2;
  string card_number = 3;
  string expiry = 4;
  string cvv = 5;
}

message CreateOrderResponse {
  string order_id = 1;
  OrderState state = 2;
  string message = 3;
}

enum OrderState {
  CREATED = 0;
  PAYMENT_PROCESSING = 1;
  CONFIRMED = 2;
  FAILED = 3;
}
```

### 3. Order Service (gRPC)

**Responsibilities:**
- Manage order lifecycle and state transitions
- Store order records
- Orchestrate payment processing
- Call Payment Service via gRPC
- Update order state based on payment result

**gRPC Server Interface:**
```protobuf
service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
}
```

**gRPC Client Interface (to Payment Service):**
```protobuf
service PaymentService {
  rpc ProcessPayment(ProcessPaymentRequest) returns (ProcessPaymentResponse);
}

message ProcessPaymentRequest {
  string order_id = 1;
  double amount = 2;
  string card_number = 3;
  string expiry = 4;
  string cvv = 5;
}

message ProcessPaymentResponse {
  string transaction_id = 1;
  PaymentStatus status = 2;
  string message = 3;
}

enum PaymentStatus {
  SUCCESS = 0;
  FAILED = 1;
}
```

**Order State Machine:**
```
CREATED → PAYMENT_PROCESSING → CONFIRMED
                ↓
              FAILED
```

### 4. Payment Service (gRPC)

**Responsibilities:**
- Accept payment requests
- Simulate payment processing with delay
- Randomly determine success or failure
- Store transaction records
- Return payment status

**gRPC Server Interface:**
```protobuf
service PaymentService {
  rpc ProcessPayment(ProcessPaymentRequest) returns (ProcessPaymentResponse);
}
```

**Processing Logic:**
- Simulate 1-2 second delay
- Generate random success/failure (50% probability)
- Create transaction record with unique ID
- Return status to caller

## Data Models

### Order Model (Order Service)

```python
class Order:
    order_id: str          # UUID
    customer_name: str
    amount: float
    card_number: str       # Last 4 digits only for storage
    state: OrderState      # CREATED, PAYMENT_PROCESSING, CONFIRMED, FAILED
    transaction_id: str    # Reference to payment transaction
    created_at: datetime
    updated_at: datetime
```

### Payment Transaction Model (Payment Service)

```python
class PaymentTransaction:
    transaction_id: str    # UUID
    order_id: str
    amount: float
    card_number: str       # Last 4 digits only
    status: PaymentStatus  # SUCCESS, FAILED
    processed_at: datetime
```

### Storage Strategy

- **Order Service**: In-memory dictionary `{order_id: Order}`
- **Payment Service**: In-memory dictionary `{transaction_id: PaymentTransaction}`
- Both services maintain independent data stores
- No shared database or direct data access between services

## Error Handling

### Error Categories

1. **Validation Errors** (API Gateway)
   - Missing required fields
   - Invalid data types
   - Return HTTP 400 Bad Request

2. **Service Unavailable** (gRPC communication)
   - Order Service unreachable
   - Payment Service unreachable
   - Return HTTP 503 Service Unavailable

3. **Payment Failures** (Payment Service)
   - Simulated payment rejection
   - Order state set to FAILED
   - Return HTTP 200 with failure status

4. **Internal Errors** (Any service)
   - Unexpected exceptions
   - Return HTTP 500 Internal Server Error

### Error Propagation

```
Payment Service (failure) → Order Service (FAILED state) → API Gateway (error response) → Frontend (failure message)
```

### Error Response Format

```json
{
  "success": false,
  "order_id": "uuid-or-null",
  "message": "Payment processing failed"
}
```

## Testing Strategy

This system requires both unit tests and property-based tests to ensure correctness across all components and communication paths.

### Unit Testing Approach

Unit tests will focus on:
- Specific examples of successful order flows
- Edge cases like empty fields, invalid amounts
- Error conditions like service unavailability
- State transition validation
- gRPC serialization/deserialization

### Property-Based Testing Approach

Property-based tests will validate universal properties using a PBT library (e.g., Hypothesis for Python, fast-check for TypeScript). Each test will run a minimum of 100 iterations with randomly generated inputs.

**PBT Library Selection:**
- Python services: Hypothesis
- React frontend tests: fast-check (if testing frontend logic)

**Test Configuration:**
- Minimum 100 iterations per property test
- Each test tagged with: `Feature: grpc-order-payment-system, Property {N}: {property_text}`

### Testing Coverage

- Unit tests validate specific scenarios and edge cases
- Property tests validate universal correctness properties
- Together they provide comprehensive coverage of functional requirements


## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property 1: Order State Transitions Follow Valid Paths

*For any* order creation request, the order state must follow one of these valid paths:
- CREATED → PAYMENT_PROCESSING → CONFIRMED (on payment success)
- CREATED → PAYMENT_PROCESSING → FAILED (on payment failure)

No other state transitions are permitted.

**Validates: Requirements 3.1, 3.2, 3.4, 3.5**

### Property 2: Payment Result Determines Final Order State

*For any* order that reaches PAYMENT_PROCESSING state, if the Payment_Service returns success, the final order state must be CONFIRMED; if the Payment_Service returns failure, the final order state must be FAILED.

**Validates: Requirements 3.4, 3.5, 7.1**

### Property 3: Request Data Completeness Through Service Chain

*For any* valid order submission from the Frontend, all required fields (name, amount, card_number, expiry, cvv) must be present and unchanged through the entire request chain: Frontend → API_Gateway → Order_Service → Payment_Service.

**Validates: Requirements 8.1, 8.2, 8.3**

### Property 4: Response Data Completeness Through Service Chain

*For any* completed order processing, the response must contain all required fields (order_id, state/status, transaction_id) propagated correctly through the response chain: Payment_Service → Order_Service → API_Gateway → Frontend.

**Validates: Requirements 8.4, 8.5, 8.6**

### Property 5: HTTP to gRPC Round-Trip Consistency

*For any* valid HTTP request to the API_Gateway, converting it to gRPC format and back to HTTP should preserve all data fields and their values.

**Validates: Requirements 2.2, 2.4**

### Property 6: Payment Transaction Persistence

*For any* payment request processed by the Payment_Service, a transaction record must be created and stored with a status that matches the returned payment result.

**Validates: Requirements 4.1, 4.4, 4.5**

### Property 7: Payment Randomness Property

*For any* sufficiently large set of payment requests (n ≥ 100), both SUCCESS and FAILED statuses must appear in the results, demonstrating true randomness rather than deterministic behavior.

**Validates: Requirements 4.3**

### Property 8: Order Service Orchestration

*For any* order in PAYMENT_PROCESSING state, the Order_Service must call the Payment_Service via gRPC before transitioning to a final state (CONFIRMED or FAILED).

**Validates: Requirements 3.3**

### Property 9: API Gateway Validation Rejects Invalid Requests

*For any* HTTP request missing required fields or containing invalid data types, the API_Gateway must reject the request with HTTP 400 status and must not call the Order_Service.

**Validates: Requirements 2.1**

### Property 10: Error Propagation Through Service Chain

*For any* error occurring in the Payment_Service or Order_Service, the error must propagate correctly through the service chain, resulting in an appropriate error response to the Frontend with correct HTTP status codes and error messages.

**Validates: Requirements 7.2, 7.3, 7.4, 7.5**

### Property 11: Frontend Displays Correct Message Based on Response

*For any* response received by the Frontend, if the response indicates success (order state CONFIRMED), the Frontend must display "order confirmed"; if the response indicates failure (order state FAILED or error), the Frontend must display "payment failed".

**Validates: Requirements 1.3, 7.4**

### Property 12: Frontend HTTP Request Contains All Form Data

*For any* form submission in the Frontend, the HTTP request sent to the API_Gateway must include all form fields (name, amount, card_number, expiry, cvv) with their corresponding values.

**Validates: Requirements 1.2**

### Property 13: Order Service Returns Final State to Caller

*For any* order processed by the Order_Service, the response returned to the API_Gateway must contain the current order state that matches the state stored in the Order_Service's data store.

**Validates: Requirements 3.6**

### Property 14: API Gateway Returns Appropriate HTTP Status Codes

*For any* response from the Order_Service, the API_Gateway must return the correct HTTP status code: 200 for successful order creation (regardless of payment outcome), 400 for validation errors, 503 for service unavailability, and 500 for internal errors.

**Validates: Requirements 2.5**


## Implementation Details

### Protocol Buffers Definition

A shared `.proto` file will define the gRPC service contracts:

```protobuf
syntax = "proto3";

package ecommerce;

// Order Service
service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
}

message CreateOrderRequest {
  string customer_name = 1;
  double amount = 2;
  string card_number = 3;
  string expiry = 4;
  string cvv = 5;
}

message CreateOrderResponse {
  string order_id = 1;
  OrderState state = 2;
  string message = 3;
  string transaction_id = 4;
}

enum OrderState {
  CREATED = 0;
  PAYMENT_PROCESSING = 1;
  CONFIRMED = 2;
  FAILED = 3;
}

// Payment Service
service PaymentService {
  rpc ProcessPayment(ProcessPaymentRequest) returns (ProcessPaymentResponse);
}

message ProcessPaymentRequest {
  string order_id = 1;
  double amount = 2;
  string card_number = 3;
  string expiry = 4;
  string cvv = 5;
}

message ProcessPaymentResponse {
  string transaction_id = 1;
  PaymentStatus status = 2;
  string message = 3;
}

enum PaymentStatus {
  SUCCESS = 0;
  FAILED = 1;
}
```

### Service Configuration

**API Gateway (Port 8000)**
- FastAPI application
- gRPC client to Order Service (port 50051)
- CORS enabled for React frontend

**Order Service (Port 50051)**
- gRPC server
- gRPC client to Payment Service (port 50052)
- In-memory order storage

**Payment Service (Port 50052)**
- gRPC server
- In-memory transaction storage
- Random payment simulation

### Data Flow Example

**Successful Order Flow:**
```
1. Frontend: POST /api/orders {name: "John", amount: 100, ...}
2. API Gateway: Validate request → CreateOrder gRPC call
3. Order Service: Create order (state=CREATED) → Update to PAYMENT_PROCESSING → ProcessPayment gRPC call
4. Payment Service: Simulate delay → Random result (SUCCESS) → Store transaction → Return response
5. Order Service: Update order (state=CONFIRMED) → Return response
6. API Gateway: Convert to JSON → Return HTTP 200
7. Frontend: Display "order confirmed"
```

**Failed Payment Flow:**
```
1-3. Same as above
4. Payment Service: Simulate delay → Random result (FAILED) → Store transaction → Return response
5. Order Service: Update order (state=FAILED) → Return response
6. API Gateway: Convert to JSON → Return HTTP 200 with failure status
7. Frontend: Display "payment failed"
```

### Security Considerations

For this learning project:
- Card details are not validated or encrypted
- No authentication or authorization
- Data stored in plain text in memory
- No PCI compliance considerations

For production systems, these would require:
- TLS/SSL for all communications
- Card data encryption and PCI DSS compliance
- Authentication tokens (JWT, OAuth)
- Secure credential management
- Database encryption at rest

### Deployment Considerations

**Development Setup:**
- Run each service in separate terminal windows
- Use localhost for all service communication
- No containerization required initially

**Optional Docker Deployment:**
- Create Dockerfile for each service
- Use docker-compose for orchestration
- Define service network for inter-service communication
- Map ports to host for frontend access

## Architectural Decisions

### Why API Gateway Pattern?

- **Single Entry Point**: Simplifies client integration and security
- **Protocol Translation**: Allows REST clients to use gRPC services
- **Service Isolation**: Internal services remain hidden from external clients
- **Future Extensibility**: Easy to add authentication, rate limiting, logging

### Why gRPC for Internal Communication?

- **Performance**: Binary protocol is faster than JSON/HTTP
- **Type Safety**: Protocol Buffers provide strong typing
- **Code Generation**: Automatic client/server code generation
- **Streaming Support**: Enables future real-time features

### Why Synchronous Communication?

- **Simplicity**: Easier to understand and debug for learning
- **Immediate Feedback**: User gets instant order confirmation
- **Consistency**: Easier to maintain data consistency

**Trade-offs:**
- Tight coupling between services
- Blocking calls can impact performance
- No resilience if Payment Service is slow

**Alternative (Advanced):**
- Event-driven architecture with message queue
- Asynchronous payment processing
- Webhook for payment status updates

### Why In-Memory Storage?

- **Simplicity**: No database setup required
- **Focus on Architecture**: Emphasizes service communication patterns
- **Easy Testing**: No database state to manage

**Trade-offs:**
- Data lost on service restart
- No persistence or durability
- Not suitable for production

**Production Alternative:**
- Order Service: PostgreSQL or MongoDB
- Payment Service: PostgreSQL with transaction support
- Each service owns its database schema
