import grpc
from concurrent import futures
import sys
import os

# Add the generated proto files to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "generated"))

import order_pb2
import order_pb2_grpc
import payment_pb2

from database import init_db, SessionLocal
from models import Order, OrderStatusEnum
from payment_client import PaymentClient


class OrderServiceServicer(order_pb2_grpc.OrderServiceServicer):
    def CreateOrder(self, request, context):
        """Create order and orchestrate payment"""
        print(f"Received order request from: {request.customer_name}")
        print(f"Amount: ${request.amount}")

        db = SessionLocal()
        payment_client = PaymentClient()

        try:
            # Step 1: Create order with CREATED status
            order = Order(
                customer_name=request.customer_name,
                amount=request.amount,
                status=OrderStatusEnum.CREATED,
            )
            db.add(order)
            db.commit()
            db.refresh(order)

            order_id = order.id
            print(f"Order {order_id} created with status CREATED")

            # Step 2: Update status to PAYMENT_PROCESSING
            order.status = OrderStatusEnum.PAYMENT_PROCESSING
            db.commit()
            print(f"Order {order_id} status updated to PAYMENT_PROCESSING")

            # Step 3: Call Payment Service
            try:
                payment_response = payment_client.process_payment(
                    order_id=order_id,
                    card_number=request.card_number,
                    expiry=request.expiry,
                    cvv=request.cvv,
                    amount=float(request.amount),
                )

                # Step 4: Update order based on payment result
                order.payment_id = payment_response.payment_id

                if payment_response.status == payment_pb2.SUCCESS:
                    order.status = OrderStatusEnum.CONFIRMED
                    db.commit()
                    print(
                        f"Order {order_id} confirmed with payment {payment_response.payment_id}"
                    )

                    return order_pb2.CreateOrderResponse(
                        order_id=order_id,
                        status=order_pb2.CONFIRMED,
                        message="Order confirmed successfully",
                        payment_id=payment_response.payment_id,
                    )
                else:
                    order.status = OrderStatusEnum.FAILED
                    db.commit()
                    print(f"Order {order_id} failed: {payment_response.message}")

                    return order_pb2.CreateOrderResponse(
                        order_id=order_id,
                        status=order_pb2.FAILED,
                        message=f"Order failed: {payment_response.message}",
                        payment_id=payment_response.payment_id,
                    )

            except grpc.RpcError as e:
                # Payment service error
                order.status = OrderStatusEnum.FAILED
                db.commit()
                print(f"Order {order_id} failed due to payment service error: {str(e)}")

                return order_pb2.CreateOrderResponse(
                    order_id=order_id,
                    status=order_pb2.FAILED,
                    message="Payment service unavailable",
                )

        except Exception as e:
            print(f"Error creating order: {str(e)}")
            db.rollback()
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Internal error: {str(e)}")
            return order_pb2.CreateOrderResponse()
        finally:
            payment_client.close()
            db.close()


def serve():
    """Start the gRPC server"""
    # Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized successfully")

    # Create gRPC server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    order_pb2_grpc.add_OrderServiceServicer_to_server(OrderServiceServicer(), server)

    port = os.getenv("ORDER_SERVICE_PORT", "50051")
    server.add_insecure_port(f"[::]:{port}")

    print(f"Order Service starting on port {port}...")
    server.start()
    print(f"Order Service listening on port {port}")

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Shutting down Order Service...")
        server.stop(0)


if __name__ == "__main__":
    serve()
