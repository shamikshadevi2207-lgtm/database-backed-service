import os
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "inventory.db"))


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection and return rows as dictionary-like objects."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables() -> None:
    """Create the products table when the application starts."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price > 0),
                quantity INTEGER NOT NULL CHECK(quantity >= 0)
            )
            """
        )


def get_db() -> Generator[sqlite3.Connection, None, None]:
    connection = get_connection()
    try:
        yield connection
    finally:
        connection.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="Database-Backed Inventory API",
    description="A CRUD REST API built with FastAPI and SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100, examples=["Laptop"])
    price: float = Field(gt=0, examples=[45000.00])
    quantity: int = Field(ge=0, examples=[10])


class ProductUpdate(ProductCreate):
    pass


class ProductResponse(ProductCreate):
    id: int


@app.get("/", tags=["General"])
def home():
    return {"message": "Welcome to the Database-Backed Inventory API"}


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "healthy", "database": "SQLite"}


@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
def create_product(product: ProductCreate, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
        (product.name, product.price, product.quantity),
    )
    db.commit()
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()
    return dict(row)


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT * FROM products ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.get("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def get_product(product_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return dict(row)


@app.put("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: sqlite3.Connection = Depends(get_db),
):
    cursor = db.execute(
        "UPDATE products SET name = ?, price = ?, quantity = ? WHERE id = ?",
        (product.name, product.price, product.quantity, product_id),
    )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    db.commit()
    row = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    return dict(row)


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute("DELETE FROM products WHERE id = ?", (product_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    db.commit()
    return {"message": "Product deleted successfully", "product_id": product_id}
