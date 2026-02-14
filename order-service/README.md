# Order Service

gRPC-based order management microservice that orchestrates the payment workflow.

## Responsibilities

- Accept order creation requests via gRPC
- Manage order lifecycle and state transitions
- Call Payment Service to process payments
- Update order status based on payment results
- Store orders in PostgreSQL

## Database Schema

**Table: orders**
- `id` (UUID, primary key)
- `customer_name` (String)
- `amount` (Decimal)
- `status` (Enum: CREATED, PAYMENT_PROCESSING, CONFIRMED, FAILED)
- `payment_id` (String, nullable)
- `created_at` (Timestamp)
- `updated_at` (Timestamp)

## Order Status Flow

```
CREATED → PAYMENT_PROCESSING → CONFIRMED (success)
                             → FAILED (failure)
```

## gRPC Service Definition

```protobuf
service OrderService {
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
}
```

## Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Generate proto files:
   ```bash
   bash generate_protos.sh
   ```

3. Set environment variables:
   ```bash
   export DATABASE_URL="postgresql://order_user:order_pass@localhost:5432/order_db"
   export ORDER_SERVICE_PORT="50051"
   export PAYMENT_SERVICE_HOST="localhost"
   export PAYMENT_SERVICE_PORT="50052"
   ```

4. Run the server:
   ```bash
   python server.py
   ```

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `ORDER_SERVICE_PORT`: gRPC server port (default: 50051)
- `PAYMENT_SERVICE_HOST`: Payment service hostname
- `PAYMENT_SERVICE_PORT`: Payment service port

## Testing

Use a gRPC client like grpcurl:

```bash
grpcurl -plaintext -d '{
  "customer_name": "John Doe",
  "amount": 99.99,
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123"
}' localhost:50051 order.OrderService/CreateOrder
```
