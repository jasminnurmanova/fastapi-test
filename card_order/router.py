from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi_jwt_auth2 import AuthJWT

from database import get_db
from card_order.schemas import AddToCartSchema, CartResponseSchema, OrderResponseSchema
from card_order.order_crud import add_to_cart, get_my_cart, remove_from_cart, clear_cart, create_order, cancel_order

router = APIRouter(prefix="/cart-order", tags=["Cart Order"])


@router.post("/cart/add", response_model=CartResponseSchema)
def add_book_to_cart(data: AddToCartSchema, db: Session = Depends(get_db), Authorize: AuthJWT = Depends()):
    return add_to_cart(db, Authorize, data.book_id, data.quantity)


@router.get("/cart", response_model=CartResponseSchema)
def my_cart(db: Session = Depends(get_db),Authorize: AuthJWT = Depends()):
    return get_my_cart(db, Authorize)


@router.delete("/cart/item/{item_id}", response_model=CartResponseSchema)
def delete_cart_item(item_id: int,db: Session = Depends(get_db),Authorize: AuthJWT = Depends()):
    return remove_from_cart(db, Authorize, item_id)


@router.delete("/cart/clear")
def clear_my_cart(db: Session = Depends(get_db),Authorize: AuthJWT = Depends()):
    return clear_cart(db, Authorize)


@router.post("/order/create", response_model=OrderResponseSchema)
def create_my_order(db: Session = Depends(get_db),Authorize: AuthJWT = Depends()):
    return create_order(db, Authorize)


@router.put("/order/cancel/{order_id}")
def cancel_my_order(order_id: int,db: Session = Depends(get_db),Authorize: AuthJWT = Depends()):
    return cancel_order(db, Authorize, order_id)