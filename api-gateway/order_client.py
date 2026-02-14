import grpc
import os
import sys

# Add the generated proto files to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import order_pb2
import order_pb2_grpc


class OrderClient:
    def __init__(self):
        order_service_host = os.getenv("ORDER_SERVICE_HOST", "localhost")
        order_service_port = os.getenv("ORDER_SERVICE_PORT", "50051")
        self.channel = grpc.insecure_channel(
            f"{order_service_host}:{order_service_port}"
        )
        self.stub = order_pb2_grpc.OrderServiceStub(self.channel)

    def create_order(self, customer_name, amount, card_number, expiry, cvv):
        """Call Order Service to create an order"""
        try:
            request = order_pb2.CreateOrderRequest(
                customer_name=customer_name,
                amount=amount,
                card_number=card_number,
                expiry=expiry,
                cvv=cvv,
            )

            response = self.stub.CreateOrder(request)
            return response
        except grpc.RpcError as e:
            print(f"Order service error: {e.code()}: {e.details()}")
            raise

    def close(self):
        """Close the gRPC channel"""
        self.channel.close()
