import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
from models import Category, Janre

# Test uchun sqlite baza
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Test bazani yaratish
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_data():
    db = TestingSessionLocal()

    # old data tozalash
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    category = Category(name="Badiiy")
    janre = Janre(name="Roman")

    db.add(category)
    db.add(janre)
    db.commit()
    db.refresh(category)
    db.refresh(janre)

    yield {
        "category_id": category.id,
        "janre_id": janre.id
    }

    db.close()


def test_create_book(setup_data):
    response = client.post("/books/", json={
        "title": "O'tkan kunlar",
        "author": "Abdulla Qodiriy",
        "price": 50000,
        "description": "Mashhur roman",
        "category_id": setup_data["category_id"],
        "janre_id": setup_data["janre_id"]
    })

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "O'tkan kunlar"
    assert data["author"] == "Abdulla Qodiriy"
    assert data["price"] == 50000


def test_get_all_books():
    response = client.get("/books/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_get_one_book():
    response = client.get("/books/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1


def test_update_book(setup_data):
    response = client.put("/books/1", json={
        "title": "Mehrobdan chayon",
        "author": "Abdulla Qodiriy",
        "price": 65000,
        "description": "Yangilangan kitob",
        "category_id": setup_data["category_id"],
        "janre_id": setup_data["janre_id"]
    })

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Mehrobdan chayon"
    assert data["price"] == 65000


def test_delete_book():
    response = client.delete("/books/1")
    assert response.status_code == 200