# 🛍️ gRPC-Based Order & Payment Microservices System

A complete distributed e-commerce backend system demonstrating microservice architecture with gRPC-based service-to-service communication, REST API Gateway, and a React frontend.

## 📐 Architecture

```
┌─────────────┐
│   React     │
│  Frontend   │
│  (Port 5173)│
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│ API Gateway │
│  (FastAPI)  │
│  (Port 8000)│
└──────┬──────┘
       │ gRPC
       ▼
┌─────────────┐         ┌──────────────┐
│   Order     │  gRPC   │   Payment    │
│  Service    ├────────►│   Service    │
│ (Port 50051)│         │ (Port 50052) │
└──────┬──────┘         └──────┬───────┘
       │                       │
       ▼                       ▼
┌─────────────┐         ┌──────────────┐
│  Order DB   │         │  Payment DB  │
│ PostgreSQL  │         │  PostgreSQL  │
│ (Port 5432) │         │  (Port 5433) │
└─────────────┘         └──────────────┘
```

## 🎯 Key Features

- **Microservice Architecture**: Three independent services with clear boundaries
- **gRPC Communication**: Internal service-to-service communication using Protocol Buffers
- **API Gateway Pattern**: Single entry point for frontend with REST-to-gRPC translation
- **Service Orchestration**: Order Service orchestrates the payment workflow
- **Database Isolation**: Each service owns its own PostgreSQL database
- **Modern Frontend**: React 18 with Vite and TypeScript
- **Containerization**: Full Docker Compose setup for easy deployment
- **Simulated Payments**: Random success/failure (50% each) for demonstration

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Ports 5173, 8000, 50051, 50052, 5432, 5433 available

### Running the System

1. **Clone the repository**
   ```bash
   cd grpc-more
   ```

2. **Start all services**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Frontend: http://localhost:5173
   - API Gateway: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Place an order**
   - Fill in customer name
   - Enter order amount
   - Provide card details (no validation required)
   - Submit and observe ~50% success rate

### Stopping the System

```bash
docker-compose down
```

To also remove volumes (databases):
```bash
docker-compose down -v
```

## 📂 Project Structure

```
grpc-more/
├── protos/                    # Protocol Buffer definitions
│   ├── order.proto           # Order service contract
│   └── payment.proto         # Payment service contract
│
├── payment-service/          # Payment microservice
│   ├── server.py            # gRPC server implementation
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Database connection
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile           # Container definition
│   └── generate_protos.sh   # Proto compilation script
│
├── order-service/           # Order microservice
│   ├── server.py           # gRPC server implementation
│   ├── models.py           # SQLAlchemy models
│   ├── database.py         # Database connection
│   ├── payment_client.py   # Payment service gRPC client
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile          # Container definition
│   └── generate_protos.sh  # Proto compilation script
│
├── api-gateway/            # API Gateway
│   ├── main.py            # FastAPI application
│   ├── models.py          # Pydantic models
│   ├── order_client.py    # Order service gRPC client
│   ├── requirements.txt   # Python dependencies
│   ├── Dockerfile         # Container definition
│   └── generate_protos.sh # Proto compilation script
│
├── frontend/              # React frontend
│   ├── src/
│   │   ├── App.tsx       # Main application
│   │   ├── api.ts        # API client
│   │   └── components/   # React components
│   ├── package.json      # Node dependencies
│   ├── vite.config.ts    # Vite configuration
│   └── Dockerfile        # Container definition
│
├── docker-compose.yml     # Docker Compose orchestration
└── README.md             # This file
```

## 🔄 System Workflow

1. **User submits order** from React frontend
2. **API Gateway** receives HTTP POST request
3. **Gateway validates** request and converts to gRPC
4. **Order Service** receives CreateOrder request:
   - Creates order with status `CREATED`
   - Updates status to `PAYMENT_PROCESSING`
   - Calls Payment Service via gRPC
5. **Payment Service** processes payment:
   - Simulates 1-2 second delay
   - Randomly returns SUCCESS or FAILED
   - Stores transaction in database
6. **Order Service** updates order:
   - Sets status to `CONFIRMED` or `FAILED`
   - Stores payment ID
7. **Gateway** converts gRPC response to JSON
8. **Frontend** displays result to user

## 🗄️ Database Schemas

### Order Service Database

**Table: orders**
- `id` (UUID, primary key)
- `customer_name` (String)
- `amount` (Decimal)
- `status` (Enum: CREATED, PAYMENT_PROCESSING, CONFIRMED, FAILED)
- `payment_id` (String, nullable)
- `created_at` (Timestamp)
- `updated_at` (Timestamp)

### Payment Service Database

**Table: payments**
- `id` (UUID, primary key)
- `order_id` (String)
- `card_number` (String, last 4 digits only)
- `amount` (Decimal)
- `status` (Enum: SUCCESS, FAILED)
- `created_at` (Timestamp)

## 🔌 API Endpoints

### API Gateway (REST)

**POST /api/orders**
- Creates a new order
- Request body:
  ```json
  {
    "name": "John Doe",
    "amount": 99.99,
    "card_number": "1234567890123456",
    "expiry": "12/25",
    "cvv": "123"
  }
  ```
- Response:
  ```json
  {
    "order_id": "uuid",
    "status": "CONFIRMED",
    "message": "Order confirmed successfully",
    "payment_id": "uuid"
  }
  ```

**GET /**
- Health check endpoint

## 🛠️ Development

### Running Services Locally (Without Docker)

#### 1. Payment Service

```bash
cd payment-service
pip install -r requirements.txt
bash generate_protos.sh
export DATABASE_URL="postgresql://payment_user:payment_pass@localhost:5433/payment_db"
python server.py
```

#### 2. Order Service

```bash
cd order-service
pip install -r requirements.txt
bash generate_protos.sh
export DATABASE_URL="postgresql://order_user:order_pass@localhost:5432/order_db"
export PAYMENT_SERVICE_HOST="localhost"
export PAYMENT_SERVICE_PORT="50052"
python server.py
```

#### 3. API Gateway

```bash
cd api-gateway
pip install -r requirements.txt
bash generate_protos.sh
export ORDER_SERVICE_HOST="localhost"
export ORDER_SERVICE_PORT="50051"
python main.py
```

#### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

### Regenerating Proto Files

Each service has a `generate_protos.sh` script:

```bash
cd payment-service  # or order-service or api-gateway
bash generate_protos.sh
```

## 🧪 Testing

### Manual Testing

1. Start all services with Docker Compose
2. Open http://localhost:5173
3. Fill in the order form:
   - Name: Any name
   - Amount: Any positive number
   - Card: Any 13-19 digit number
   - Expiry: Any format (e.g., 12/25)
   - CVV: Any 3-4 digits
4. Submit multiple times to observe random success/failure

### Using curl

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

### Checking Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f order-service
docker-compose logs -f payment-service
docker-compose logs -f api-gateway
```

### Database Access

**Order Database:**
```bash
docker exec -it order-db psql -U order_user -d order_db
```

**Payment Database:**
```bash
docker exec -it payment-db psql -U payment_user -d payment_db
```

## 🏗️ Technology Stack

| Component | Technology |
|-----------|-----------|
| Frontend | React 18, TypeScript, Vite |
| API Gateway | FastAPI, Python 3.11 |
| Services | Python 3.11, gRPC |
| Protocol | Protocol Buffers (proto3) |
| Databases | PostgreSQL 15 |
| ORM | SQLAlchemy |
| Containerization | Docker, Docker Compose |

## 🎓 Learning Objectives Demonstrated

✅ **Microservice Architecture**: Clear service boundaries and responsibilities  
✅ **API Gateway Pattern**: Single entry point for clients  
✅ **gRPC Communication**: Efficient internal service communication  
✅ **REST-to-gRPC Translation**: Protocol conversion at gateway  
✅ **Service Orchestration**: Order service coordinates payment workflow  
✅ **Database Isolation**: Each service owns its data  
✅ **Distributed State Management**: Order status across services  
✅ **Failure Handling**: Graceful handling of payment failures  
✅ **Containerization**: Full Docker setup for deployment  

## 🔍 Troubleshooting

### Services won't start

- Check if ports are available: `lsof -i :5173,8000,50051,50052,5432,5433`
- Ensure Docker is running: `docker ps`
- Check logs: `docker-compose logs`

### Frontend can't connect to API

- Verify API Gateway is running: `curl http://localhost:8000/`
- Check CORS configuration in `api-gateway/main.py`
- Ensure `VITE_API_URL` environment variable is set correctly

### gRPC connection errors

- Verify service hostnames in Docker network
- Check service dependencies in `docker-compose.yml`
- Ensure proto files are compiled correctly

### Database connection errors

- Wait for databases to be healthy: `docker-compose ps`
- Check database credentials in `docker-compose.yml`
- Verify `DATABASE_URL` environment variables

## 📝 Notes

- Payment processing is simulated with 50% random success rate
- Card details are not validated (demonstration purposes only)
- Only last 4 digits of card numbers are stored
- All services use UTC timestamps
- Database data persists in Docker volumes

## 🚀 Future Enhancements (Optional)

- [ ] Timeout handling for gRPC calls
- [ ] Retry mechanism with exponential backoff
- [ ] Circuit breaker pattern
- [ ] Event-driven architecture with message queue
- [ ] Service discovery (Consul/Eureka)
- [ ] Distributed tracing (Jaeger)
- [ ] Metrics and monitoring (Prometheus/Grafana)
- [ ] API authentication and authorization
- [ ] Rate limiting
- [ ] Comprehensive test suite

## 📄 License

This project is for educational purposes.

---

**Built with ❤️ to demonstrate microservice architecture patterns**
