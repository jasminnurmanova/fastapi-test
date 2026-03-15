from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi_jwt_auth2 import AuthJWT
from fastapi_jwt_auth2.exceptions import AuthJWTException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import SQLAlchemyError

from models import Customer, Book
from card_order.models import Cart, CartItem, Order, OrderItem


def get_current_customer(db: Session, Authorize: AuthJWT):
    try:
        Authorize.jwt_required()
    except AuthJWTException as e:
        raise HTTPException(status_code=401, detail=f"Yaroqsiz token: {e.message}")

    current_user = Authorize.get_jwt_subject()
    db_user = db.query(Customer).filter(Customer.username == current_user).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")

    return db_user


def get_or_create_cart(db: Session, customer_id: int):
    cart = db.query(Cart).filter(Cart.customer_id == customer_id).first()
    if not cart:
        cart = Cart(customer_id=customer_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def add_to_cart(db: Session, Authorize: AuthJWT, book_id: int, quantity: int):
    db_user = get_current_customer(db, Authorize)

    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity 0 dan katta bo'lishi kerak")

    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Kitob topilmadi")

    cart = get_or_create_cart(db, db_user.id)

    db_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.book_id == book_id
    ).first()

    try:
        if db_item:
            db_item.quantity += quantity
        else:
            new_item = CartItem(cart_id=cart.id, book_id=book_id, quantity=quantity)
            db.add(new_item)

        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Cartga qo'shishda xatolik")

    updated_cart = db.query(Cart).options(joinedload(Cart.items)).filter(Cart.id == cart.id).first()
    return updated_cart


def get_my_cart(db: Session, Authorize: AuthJWT):
    db_user = get_current_customer(db, Authorize)
    cart = db.query(Cart).options(joinedload(Cart.items)).filter(Cart.customer_id == db_user.id).first()

    if not cart:
        cart = get_or_create_cart(db, db_user.id)

    return cart


def remove_from_cart(db: Session, Authorize: AuthJWT, item_id: int):
    db_user = get_current_customer(db, Authorize)
    cart = get_or_create_cart(db, db_user.id)

    db_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == cart.id
    ).first()

    if not db_item:
        raise HTTPException(status_code=404, detail="Cart item topilmadi")

    try:
        db.delete(db_item)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Mahsulotni savatdan o'chirishda xatolik")

    updated_cart = db.query(Cart).options(joinedload(Cart.items)).filter(Cart.id == cart.id).first()
    return updated_cart


def clear_cart(db: Session, Authorize: AuthJWT):
    db_user = get_current_customer(db, Authorize)
    cart = get_or_create_cart(db, db_user.id)

    try:
        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Savatni tozalashda xatolik")

    return jsonable_encoder({
        "status": 200,
        "message": "Savat tozalandi"
    })


def create_order(db: Session, Authorize: AuthJWT):
    db_user = get_current_customer(db, Authorize)

    cart = db.query(Cart).options(joinedload(Cart.items)).filter(Cart.customer_id == db_user.id).first()

    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Savat bo'sh")

    try:
        new_order = Order(customer_id=db_user.id, status="active")
        db.add(new_order)
        db.flush()

        for item in cart.items:
            order_item = OrderItem(
                order_id=new_order.id,
                book_id=item.book_id,
                quantity=item.quantity
            )
            db.add(order_item)

        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        db.commit()
        db.refresh(new_order)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Order yaratishda xatolik")

    created_order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == new_order.id).first()
    return created_order


def cancel_order(db: Session, Authorize: AuthJWT, order_id: int):
    db_user = get_current_customer(db, Authorize)

    db_order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == db_user.id
    ).first()

    if not db_order:
        raise HTTPException(status_code=404, detail="Order topilmadi")

    if db_order.status == "cancelled":
        raise HTTPException(status_code=400, detail="Order allaqachon cancel qilingan")

    try:
        db_order.status = "cancelled"
        db.commit()
        db.refresh(db_order)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Orderni cancel qilishda xatolik")

    return jsonable_encoder({
        "status": 200,
        "message": "Order cancel qilindi"
    })