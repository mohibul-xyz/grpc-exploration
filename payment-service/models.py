import uuid
from datetime import datetime
from sqlalchemy import Column, String, Numeric, DateTime, Enum
import enum
from database import Base


class PaymentStatusEnum(enum.Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class Payment(Base):
    __tablename__ = "payments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id = Column(String, nullable=False, index=True)
    card_number = Column(String, nullable=False)  # Last 4 digits only
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(Enum(PaymentStatusEnum), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return (
            f"<Payment(id={self.id}, order_id={self.order_id}, status={self.status})>"
        )
