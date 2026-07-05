"""Creates shop.db, a small SQLite sample database for the SQL agents demo."""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "shop.db"

SCHEMA = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    city TEXT NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    order_date DATE NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);
"""

CUSTOMERS = [
    ("Alice Nguyen", "alice@example.com", "San Francisco"),
    ("Ben Carter", "ben@example.com", "Austin"),
    ("Carla Diaz", "carla@example.com", "Chicago"),
    ("David Kim", "david@example.com", "Seattle"),
    ("Elena Petrova", "elena@example.com", "New York"),
    ("Farid Hassan", "farid@example.com", "Denver"),
    ("Grace Liu", "grace@example.com", "Boston"),
    ("Hiro Tanaka", "hiro@example.com", "San Francisco"),
]

PRODUCTS = [
    ("Wireless Mouse", "Electronics", 25.99),
    ("Mechanical Keyboard", "Electronics", 89.99),
    ("USB-C Hub", "Electronics", 34.50),
    ("Standing Desk", "Furniture", 349.00),
    ("Office Chair", "Furniture", 219.99),
    ("Notebook Set", "Office Supplies", 12.49),
    ("Desk Lamp", "Furniture", 42.00),
    ("Noise-Cancelling Headphones", "Electronics", 199.99),
]

STATUSES = ["completed", "completed", "completed", "pending", "cancelled"]


def build():
    random.seed(42)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)

    start = date(2025, 1, 1)
    for i, (name, email, city) in enumerate(CUSTOMERS, start=1):
        signup = start + timedelta(days=random.randint(0, 300))
        conn.execute(
            "INSERT INTO customers (id, name, email, city, signup_date) VALUES (?, ?, ?, ?, ?)",
            (i, name, email, city, signup.isoformat()),
        )

    for i, (name, category, price) in enumerate(PRODUCTS, start=1):
        conn.execute(
            "INSERT INTO products (id, name, category, price) VALUES (?, ?, ?, ?)",
            (i, name, category, price),
        )

    order_id = 1
    item_id = 1
    for _ in range(40):
        customer_id = random.randint(1, len(CUSTOMERS))
        order_date = start + timedelta(days=random.randint(0, 360))
        status = random.choice(STATUSES)
        conn.execute(
            "INSERT INTO orders (id, customer_id, order_date, status) VALUES (?, ?, ?, ?)",
            (order_id, customer_id, order_date.isoformat(), status),
        )
        for _ in range(random.randint(1, 4)):
            product_id = random.randint(1, len(PRODUCTS))
            quantity = random.randint(1, 3)
            unit_price = PRODUCTS[product_id - 1][2]
            conn.execute(
                "INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) "
                "VALUES (?, ?, ?, ?, ?)",
                (item_id, order_id, product_id, quantity, unit_price),
            )
            item_id += 1
        order_id += 1

    conn.commit()
    conn.close()
    print(f"Created {DB_PATH} with {len(CUSTOMERS)} customers, {len(PRODUCTS)} products, "
          f"{order_id - 1} orders, {item_id - 1} order items.")


if __name__ == "__main__":
    build()
