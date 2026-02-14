# API Gateway

FastAPI-based REST API Gateway that translates HTTP requests to gRPC calls.

## Responsibilities

- Expose REST endpoints to frontend clients
- Validate incoming HTTP requests
- Convert REST requests to gRPC format
- Call Order Service via gRPC
- Convert gRPC responses back to JSON
- Handle CORS for frontend access

## REST Endpoints

### POST /api/orders
Create a new order

**Request:**
```json
{
  "name": "John Doe",
  "amount": 99.99,
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123"
}
```

**Response (Success):**
```json
{
  "order_id": "uuid",
  "status": "CONFIRMED",
  "message": "Order confirmed successfully",
  "payment_id": "uuid"
}
```

**Response (Failure):**
```json
{
  "order_id": "uuid",
  "status": "FAILED",
  "message": "Order failed: Payment declined by bank",
  "payment_id": "uuid"
}
```

### GET /
Health check endpoint

### GET /docs
Interactive API documentation (Swagger UI)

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
   export API_GATEWAY_PORT="8000"
   export ORDER_SERVICE_HOST="localhost"
   export ORDER_SERVICE_PORT="50051"
   ```

4. Run the server:
   ```bash
   python main.py
   ```

5. Access the API:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs

## Environment Variables

- `API_GATEWAY_PORT`: HTTP server port (default: 8000)
- `ORDER_SERVICE_HOST`: Order service hostname
- `ORDER_SERVICE_PORT`: Order service port

## CORS Configuration

The gateway allows requests from:
- http://localhost:5173 (Vite dev server)
- http://localhost:3000 (Alternative React dev server)

## Testing

Using curl:
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "amount": 99.99,
    "card_number": "1234567890123456",
    "expiry": "12/25",
    "cvv": "123"
  }'
```

Using httpie:
```bash
http POST localhost:8000/api/orders \
  name="John Doe" \
  amount:=99.99 \
  card_number="1234567890123456" \
  expiry="12/25" \
  cvv="123"
```
