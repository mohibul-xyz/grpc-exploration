from pydantic import BaseModel, Field
from typing import Optional


class CreateOrderRequest(BaseModel):
    """Request model for creating an order"""

    name: str = Field(..., description="Customer name", min_length=1)
    amount: float = Field(..., description="Order amount", gt=0)
    card_number: str = Field(
        ..., description="Card number", min_length=13, max_length=19
    )
    expiry: str = Field(..., description="Card expiry date (MM/YY)")
    cvv: str = Field(..., description="Card CVV", min_length=3, max_length=4)


class CreateOrderResponse(BaseModel):
    """Response model for order creation"""

    order_id: str
    status: str
    message: str
    payment_id: Optional[str] = None
