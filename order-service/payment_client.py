import grpc
import os
import sys

# Add the generated proto files to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import payment_pb2
import payment_pb2_grpc


class PaymentClient:
    def __init__(self):
        payment_service_host = os.getenv("PAYMENT_SERVICE_HOST", "localhost")
        payment_service_port = os.getenv("PAYMENT_SERVICE_PORT", "50052")
        self.channel = grpc.insecure_channel(
            f"{payment_service_host}:{payment_service_port}"
        )
        self.stub = payment_pb2_grpc.PaymentServiceStub(self.channel)

    def process_payment(self, order_id, card_number, expiry, cvv, amount):
        """Call Payment Service to process payment"""
        try:
            request = payment_pb2.ProcessPaymentRequest(
                order_id=order_id,
                card_number=card_number,
                expiry=expiry,
                cvv=cvv,
                amount=amount,
            )

            response = self.stub.ProcessPayment(request)
            return response
        except grpc.RpcError as e:
            print(f"Payment service error: {e.code()}: {e.details()}")
            raise

    def close(self):
        """Close the gRPC channel"""
        self.channel.close()
