import grpc
from concurrent import futures
import time
import random
import sys
import os

# Add the generated proto files to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import payment_pb2
import payment_pb2_grpc

from database import init_db, SessionLocal
from models import Payment, PaymentStatusEnum


class PaymentServiceServicer(payment_pb2_grpc.PaymentServiceServicer):
    def ProcessPayment(self, request, context):
        """Process payment request"""
        print(f"Received payment request for order: {request.order_id}")
        print(f"Amount: ${request.amount}")

        # Simulate processing delay (1-2 seconds)
        delay = random.uniform(1.0, 2.0)
        time.sleep(delay)

        # Randomly determine success or failure (50% chance each)
        is_success = random.choice([True, False])

        # Store last 4 digits of card number only
        last_4_digits = (
            request.card_number[-4:]
            if len(request.card_number) >= 4
            else request.card_number
        )

        # Create payment record in database
        db = SessionLocal()
        try:
            payment = Payment(
                order_id=request.order_id,
                card_number=last_4_digits,
                amount=request.amount,
                status=(
                    PaymentStatusEnum.SUCCESS
                    if is_success
                    else PaymentStatusEnum.FAILED
                ),
            )
            db.add(payment)
            db.commit()
            db.refresh(payment)

            payment_id = payment.id

            if is_success:
                print(f"Payment {payment_id} succeeded for order {request.order_id}")
                return payment_pb2.ProcessPaymentResponse(
                    payment_id=payment_id,
                    status=payment_pb2.SUCCESS,
                    message="Payment processed successfully",
                )
            else:
                print(f"Payment {payment_id} failed for order {request.order_id}")
                return payment_pb2.ProcessPaymentResponse(
                    payment_id=payment_id,
                    status=payment_pb2.FAILED,
                    message="Payment declined by bank",
                )
        except Exception as e:
            print(f"Error processing payment: {str(e)}")
            db.rollback()
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Internal error: {str(e)}")
            return payment_pb2.ProcessPaymentResponse()
        finally:
            db.close()


def serve():
    """Start the gRPC server"""
    # Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized successfully")

    # Create gRPC server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(
        PaymentServiceServicer(), server
    )

    port = os.getenv("PAYMENT_SERVICE_PORT", "50052")
    server.add_insecure_port(f"[::]:{port}")

    print(f"Payment Service starting on port {port}...")
    server.start()
    print(f"Payment Service listening on port {port}")

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down Payment Service...")
        server.stop(0)


if __name__ == "__main__":
    serve()
