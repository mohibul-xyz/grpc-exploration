import uuid
from datetime import datetime
from sqlalchemy import Column, String, Numeric, DateTime, Enum
import enum
from database import Base


class OrderStatusEnum(enum.Enum):
    CREATED = "CREATED"
    PAYMENT_PROCESSING = "PAYMENT_PROCESSING"
    CONFIRMED = "CONFIRMED"
    FAILED = "FAILED"


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    customer_name = Column(String, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(Enum(OrderStatusEnum), nullable=False)
    payment_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    def __repr__(self):
        return f"<Order(id={self.id}, customer_name={self.customer_name}, status={self.status})>"
