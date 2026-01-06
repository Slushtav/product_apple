from flask import Flask, render_template, redirect, url_for, session
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "apple_secret")

# ================= DATABASE =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database.db")

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    db = get_db()

    # PRODUCTS
    db.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            image TEXT,
            description TEXT
        )
    """)

    # ORDERS
    db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total INTEGER,
            created_at TEXT
        )
    """)

    # ORDER ITEMS
    db.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_name TEXT,
            price INTEGER
        )
    """)

    # ISI PRODUK JIKA KOSONG
    check = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if check == 0:
        products = [
            ("MacBook Air M5", 18999000, "MacBookAirM5.jpeg", "Laptop Apple ringan dan cepat"),
            ("iPad Pro", 15999000, "iPadPro.webp", "Tablet profesional"),
            ("iPhone 15 Pro", 17999000, "iPhone15Pro.webp", "Smartphone flagship")
        ]
        db.executemany(
            "INSERT INTO products (name, price, image, description) VALUES (?,?,?,?)",
            products
        )

    db.commit()


# ================= ROUTES =================

@app.route("/")
def index():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    return render_template("index.html", products=products)


@app.route("/product/<int:id>")
def product_detail(id):
    db = get_db()
    product = db.execute(
        "SELECT * FROM products WHERE id=?",
        (id,)
    ).fetchone()
    return render_template("product_detail.html", product=product)


# ================= CART =================

@app.route("/add-to-cart/<int:id>")
def add_to_cart(id):
    cart = session.get("cart", [])
    cart.append(id)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    cart = session.get("cart", [])
    db = get_db()
    products = []
    total = 0

    for product_id in cart:
        product = db.execute(
            "SELECT * FROM products WHERE id=?",
            (product_id,)
        ).fetchone()

        if product:
            products.append(product)
            total += product["price"]

    return render_template("cart.html", products=products, total=total)


@app.route("/remove-from-cart/<int:id>")
def remove_from_cart(id):
    cart = session.get("cart", [])
    if id in cart:
        cart.remove(id)
    session["cart"] = cart
    return redirect(url_for("cart"))


# ================= CHECKOUT =================

@app.route("/checkout")
def checkout():
    cart = session.get("cart", [])
    db = get_db()

    if not cart:
        return redirect(url_for("cart"))

    total = 0
    items = []

    for product_id in cart:
        product = db.execute(
            "SELECT name, price FROM products WHERE id=?",
            (product_id,)
        ).fetchone()

        if product:
            items.append(product)
            total += product["price"]

    created_at = datetime.now().strftime("%d-%m-%Y %H:%M")

    cursor = db.execute(
        "INSERT INTO orders (total, created_at) VALUES (?, ?)",
        (total, created_at)
    )
    order_id = cursor.lastrowid

    for item in items:
        db.execute(
            """
            INSERT INTO order_items (order_id, product_name, price)
            VALUES (?, ?, ?)
            """,
            (order_id, item["name"], item["price"])
        )

    db.commit()
    session["cart"] = []

    return redirect(url_for("orders"))


# ================= ORDERS =================

@app.route("/orders")
def orders():
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()
    return render_template("orders.html", orders=orders)


@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    db = get_db()

    order = db.execute(
        "SELECT * FROM orders WHERE id=?",
        (order_id,)
    ).fetchone()

    items = db.execute(
        "SELECT * FROM order_items WHERE order_id=?",
        (order_id,)
    ).fetchall()

    return render_template(
        "order_detail.html",
        order=order,
        items=items
    )


# ================= INIT DB =================
init_db()

# ================= RUN LOCAL =================
if __name__ == "__main__":
    app.run(debug=True)
