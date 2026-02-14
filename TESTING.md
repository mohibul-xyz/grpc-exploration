# Testing Guide

This guide provides comprehensive testing instructions for the gRPC-Based Order & Payment Microservices System.

## Quick Test

1. **Start the system:**
   ```bash
   ./start.sh
   # or
   docker-compose up --build
   ```

2. **Open browser:**
   ```
   http://localhost:5173
   ```

3. **Submit test order:**
   - Name: `John Doe`
   - Amount: `99.99`
   - Card: `1234567890123456`
   - Expiry: `12/25`
   - CVV: `123`

4. **Observe result:**
   - ~50% chance of success (CONFIRMED)
   - ~50% chance of failure (FAILED)

## API Testing

### Using curl

**Test Order Creation:**
```bash
curl -X POST http://localhost:8000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "amount": 149.99,
    "card_number": "4111111111111111",
    "expiry": "03/26",
    "cvv": "456"
  }'
```

**Expected Success Response:**
```json
{
  "order_id": "a1b2c3d4-...",
  "status": "CONFIRMED",
  "message": "Order confirmed successfully",
  "payment_id": "e5f6g7h8-..."
}
```

**Expected Failure Response:**
```json
{
  "order_id": "a1b2c3d4-...",
  "status": "FAILED",
  "message": "Order failed: Payment declined by bank",
  "payment_id": "e5f6g7h8-..."
}
```

**Health Check:**
```bash
curl http://localhost:8000/
```

### Using httpie

```bash
http POST localhost:8000/api/orders \
  name="Alice Johnson" \
  amount:=79.50 \
  card_number="5555555555554444" \
  expiry="06/27" \
  cvv="789"
```

### Using Postman

1. Create new POST request
2. URL: `http://localhost:8000/api/orders`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
   ```json
   {
     "name": "Bob Wilson",
     "amount": 199.99,
     "card_number": "378282246310005",
     "expiry": "09/28",
     "cvv": "1234"
   }
   ```

## Service Testing

### Payment Service (gRPC)

Using grpcurl:

```bash
# Install grpcurl if not already installed
# brew install grpcurl  # macOS
# apt-get install grpcurl  # Ubuntu

grpcurl -plaintext -d '{
  "order_id": "test-order-123",
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123",
  "amount": 99.99
}' localhost:50052 payment.PaymentService/ProcessPayment
```

### Order Service (gRPC)

```bash
grpcurl -plaintext -d '{
  "customer_name": "Test User",
  "amount": 99.99,
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123"
}' localhost:50051 order.OrderService/CreateOrder
```

## Database Testing

### Connect to Order Database

```bash
docker exec -it order-db psql -U order_user -d order_db
```

**Query orders:**
```sql
SELECT * FROM orders ORDER BY created_at DESC LIMIT 10;
```

**Check order counts by status:**
```sql
SELECT status, COUNT(*) FROM orders GROUP BY status;
```

### Connect to Payment Database

```bash
docker exec -it payment-db psql -U payment_user -d payment_db
```

**Query payments:**
```sql
SELECT * FROM payments ORDER BY created_at DESC LIMIT 10;
```

**Check payment success rate:**
```sql
SELECT 
  status, 
  COUNT(*) as count,
  ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as percentage
FROM payments 
GROUP BY status;
```

## Load Testing

### Using Apache Bench

```bash
# Install ab if not already installed
# apt-get install apache2-utils  # Ubuntu

# Create test data file
cat > order.json << EOF
{
  "name": "Load Test User",
  "amount": 99.99,
  "card_number": "1234567890123456",
  "expiry": "12/25",
  "cvv": "123"
}
EOF

# Run 100 requests with 10 concurrent connections
ab -n 100 -c 10 -T 'application/json' -p order.json \
  http://localhost:8000/api/orders
```

### Using wrk

```bash
# Install wrk
# brew install wrk  # macOS

# Create Lua script for POST requests
cat > post.lua << 'EOF'
wrk.method = "POST"
wrk.body   = '{"name":"Load Test","amount":99.99,"card_number":"1234567890123456","expiry":"12/25","cvv":"123"}'
wrk.headers["Content-Type"] = "application/json"
EOF

# Run load test
wrk -t4 -c100 -d30s -s post.lua http://localhost:8000/api/orders
```

## Monitoring and Logs

### View All Logs

```bash
docker-compose logs -f
```

### View Service-Specific Logs

```bash
# Payment Service
docker-compose logs -f payment-service

# Order Service
docker-compose logs -f order-service

# API Gateway
docker-compose logs -f api-gateway

# Frontend
docker-compose logs -f frontend
```

### View Database Logs

```bash
# Order Database
docker-compose logs -f order-db

# Payment Database
docker-compose logs -f payment-db
```

### Follow Logs with Filtering

```bash
# Show only errors
docker-compose logs -f | grep -i error

# Show payment processing
docker-compose logs -f payment-service | grep -i "payment"

# Show order creation
docker-compose logs -f order-service | grep -i "order"
```

## Service Health Checks

### Check All Services

```bash
docker-compose ps
```

### Check Individual Service Health

```bash
# API Gateway
curl http://localhost:8000/

# Check if services are listening
netstat -tuln | grep -E '5173|8000|50051|50052|5432|5433'
```

## Test Scenarios

### Scenario 1: Successful Order Flow

1. Submit order via frontend
2. Check API Gateway logs: `docker-compose logs api-gateway`
3. Check Order Service logs: `docker-compose logs order-service`
4. Check Payment Service logs: `docker-compose logs payment-service`
5. Verify order in database:
   ```bash
   docker exec -it order-db psql -U order_user -d order_db -c "SELECT * FROM orders ORDER BY created_at DESC LIMIT 1;"
   ```
6. Verify payment in database:
   ```bash
   docker exec -it payment-db psql -U payment_user -d payment_db -c "SELECT * FROM payments ORDER BY created_at DESC LIMIT 1;"
   ```

### Scenario 2: Multiple Rapid Orders

1. Submit 10 orders quickly via frontend
2. Observe success/failure distribution (~50/50)
3. Check database counts:
   ```bash
   docker exec -it order-db psql -U order_user -d order_db -c "SELECT status, COUNT(*) FROM orders GROUP BY status;"
   ```

### Scenario 3: Service Recovery

1. Stop Payment Service:
   ```bash
   docker-compose stop payment-service
   ```
2. Try to create order (should fail gracefully)
3. Restart Payment Service:
   ```bash
   docker-compose start payment-service
   ```
4. Create order again (should work)

### Scenario 4: Database Persistence

1. Create several orders
2. Stop all services:
   ```bash
   docker-compose down
   ```
3. Restart services:
   ```bash
   docker-compose up -d
   ```
4. Verify data persists:
   ```bash
   docker exec -it order-db psql -U order_user -d order_db -c "SELECT COUNT(*) FROM orders;"
   ```

## Performance Metrics

### Expected Response Times

- Frontend → API Gateway: < 50ms
- API Gateway → Order Service: < 100ms
- Order Service → Payment Service: 1-2 seconds (simulated delay)
- Total end-to-end: ~1.5-2.5 seconds

### Expected Throughput

- API Gateway: ~100-500 req/s (depends on hardware)
- Order Service: ~50-200 req/s (limited by payment processing)
- Payment Service: ~50-200 req/s (with simulated delay)

## Troubleshooting Tests

### Test fails with "Connection refused"

```bash
# Check if services are running
docker-compose ps

# Restart services
docker-compose restart
```

### Test fails with "Database connection error"

```bash
# Check database health
docker-compose ps | grep db

# Wait for databases to be ready
docker-compose logs payment-db | grep "ready to accept connections"
docker-compose logs order-db | grep "ready to accept connections"
```

### Frontend can't reach API

```bash
# Check API Gateway
curl http://localhost:8000/

# Check CORS headers
curl -H "Origin: http://localhost:5173" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8000/api/orders -v
```

## Cleanup

### Remove all containers and volumes

```bash
docker-compose down -v
```

### Remove all images

```bash
docker-compose down --rmi all -v
```

### Full cleanup

```bash
docker-compose down -v
docker system prune -a
```

## Automated Testing (Future Enhancement)

Consider adding:
- Unit tests for each service
- Integration tests for service communication
- End-to-end tests with Selenium/Playwright
- Contract tests for gRPC interfaces
- Performance regression tests
