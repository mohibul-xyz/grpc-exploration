# Payment Service

gRPC-based payment processing microservice.

## Responsibilities

- Accept payment requests via gRPC
- Simulate payment processing with random success/failure
- Store payment transactions in PostgreSQL
- Return payment status to caller

## Database Schema

**Table: payments**
- `id` (UUID, primary key)
- `order_id` (String, indexed)
- `card_number` (String, last 4 digits only)
- `amount` (Decimal)
- `status` (Enum: SUCCESS, FAILED)
- `created_at` (Timestamp)

## gRPC Service Definition

```protobuf
service PaymentService {
  rpc ProcessPayment(ProcessPaymentRequest) returns (ProcessPaymentResponse);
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
   export DATABASE_URL="postgresql://payment_user:payment_pass@localhost:5433/payment_db"
   export PAYMENT_SERVICE_PORT="50052"
   ```

4. Run the server:
   ```bash
   python server.py
   ```

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `PAYMENT_SERVICE_PORT`: gRPC server port (default: 50052)

## Testing

Use a gRPC client like grpcurl:

```bash
grpcurl -plaintext -d '{
  "order_id": "test-order-123",
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123",
  "amount": 99.99
}' localhost:50052 payment.PaymentService/ProcessPayment
```
