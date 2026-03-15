from pydantic import BaseModel
from typing import List


class AddToCartSchema(BaseModel):
    book_id: int
    quantity: int


class CartItemResponseSchema(BaseModel):
    id: int
    book_id: int
    quantity: int

    class Config:
        from_attributes = True


class CartResponseSchema(BaseModel):
    id: int
    customer_id: int
    items: List[CartItemResponseSchema] = []

    class Config:
        from_attributes = True


class OrderItemResponseSchema(BaseModel):
    id: int
    book_id: int
    quantity: int

    class Config:
        from_attributes = True


class OrderResponseSchema(BaseModel):
    id: int
    customer_id: int
    status: str
    items: List[OrderItemResponseSchema] = []

    class Config:
        from_attributes = True