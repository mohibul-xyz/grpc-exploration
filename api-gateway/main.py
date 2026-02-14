from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import grpc
import sys
import os
import order_pb2
from models import CreateOrderRequest, CreateOrderResponse
from order_client import OrderClient
import uvicorn

# Add the generated proto files to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

# Create FastAPI app
app = FastAPI(
    title="Order API Gateway",
    description="REST API Gateway for gRPC-based Order & Payment Microservices",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
    ],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {"status": "ok", "service": "API Gateway"}


@app.post("/api/orders", response_model=CreateOrderResponse)
def create_order(order_request: CreateOrderRequest):
    """
    Create a new order

    This endpoint accepts order details from the frontend,
    validates the request, and forwards it to the Order Service via gRPC.
    """
    order_client = OrderClient()

    try:
        # Call Order Service via gRPC
        grpc_response = order_client.create_order(
            customer_name=order_request.name,
            amount=order_request.amount,
            card_number=order_request.card_number,
            expiry=order_request.expiry,
            cvv=order_request.cvv,
        )

        # Map gRPC status to string
        status_map = {
            order_pb2.CREATED: "CREATED",
            order_pb2.PAYMENT_PROCESSING: "PAYMENT_PROCESSING",
            order_pb2.CONFIRMED: "CONFIRMED",
            order_pb2.FAILED: "FAILED",
        }

        status_str = status_map.get(grpc_response.status, "UNKNOWN")

        # Convert gRPC response to REST response
        return CreateOrderResponse(
            order_id=grpc_response.order_id,
            status=status_str,
            message=grpc_response.message,
            payment_id=grpc_response.payment_id if grpc_response.payment_id else None,
        )

    except grpc.RpcError as e:
        # Handle gRPC errors
        if e.code() == grpc.StatusCode.UNAVAILABLE:
            raise HTTPException(
                status_code=503, detail="Order service is currently unavailable"
            )
        else:
            raise HTTPException(
                status_code=500, detail=f"Internal server error: {e.details()}"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
    finally:
        order_client.close()


if __name__ == "__main__":

    port = int(os.getenv("API_GATEWAY_PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
