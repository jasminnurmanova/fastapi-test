from fastapi import FastAPI
import auth_router
from products_router import router
from database import engine, Base
from models import Book
from fastapi_jwt_auth2 import AuthJWT
from schemas import Settings
from card_order.router import router as cart_order_router
@AuthJWT.load_config
def get_config():
    return Settings()


app = FastAPI()



Base.metadata.create_all(bind=engine)

app.include_router(router, prefix="/books")
app.include_router(auth_router.auth_router, prefix="/auth")
app.include_router(cart_order_router, prefix="/cart-order")