
# ============================================================
# SWEET CRAVINGS BAKERY WEBSITE
# FLASK + PYTHON + HTML + CSS + JAVASCRIPT + SQLITE
# GOOGLE COLAB SINGLE-CELL PROJECT
# ============================================================

!pip -q install flask

import os
import time
import threading
from google.colab import output

# Create folders
os.makedirs("templates", exist_ok=True)
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)

# ============================================================
# 1. DATABASE MODULE
# ============================================================

database_code = r'''
import sqlite3
from werkzeug.security import generate_password_hash

def get_db():
    conn = sqlite3.connect("bakery.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        customer TEXT,
        phone TEXT,
        address TEXT,
        items TEXT,
        total REAL,
        payment TEXT,
        status TEXT DEFAULT 'Awaiting Payment Confirmation',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
'''

with open("database.py", "w") as f:
    f.write(database_code)

# ============================================================
# 2. PRODUCTS MODULE
# ============================================================

products_code = r'''
PRODUCTS = [
    {
        "id": 1,
        "name": "Chocolate Cake",
        "category": "Cakes",
        "price": 650,
        "image": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600",
        "description": "Delicious chocolate cream cake."
    },
    {
        "id": 2,
        "name": "Strawberry Cake",
        "category": "Cakes",
        "price": 550,
        "image": "https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=600",
        "description": "Fresh strawberry flavoured cake."
    },
    {
        "id": 3,
        "name": "Vanilla Cupcake",
        "category": "Cupcakes",
        "price": 100,
        "image": "https://images.unsplash.com/photo-1486427944299-d1955d23e34d?w=600",
        "description": "Soft and creamy vanilla cupcake."
    },
    {
        "id": 4,
        "name": "Chocolate Cookies",
        "category": "Cookies",
        "price": 150,
        "image": "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=600",
        "description": "Crunchy chocolate chip cookies."
    },
    {
        "id": 5,
        "name": "Croissant",
        "category": "Bread",
        "price": 120,
        "image": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=600",
        "description": "Fresh buttery croissant."
    },
    {
        "id": 6,
        "name": "Chocolate Donuts",
        "category": "Donuts",
        "price": 90,
        "image": "https://images.unsplash.com/photo-1551024506-0bccd828d307?w=600",
        "description": "Sweet and tasty chocolate donuts."
    },
    {
        "id": 7,
        "name": "Red Velvet Cake",
        "category": "Cakes",
        "price": 750,
        "image": "https://images.unsplash.com/photo-1586788680434-30d324b2d46f?w=600",
        "description": "Premium red velvet cake."
    },
    {
        "id": 8,
        "name": "Chocolate Brownie",
        "category": "Desserts",
        "price": 130,
        "image": "https://images.unsplash.com/photo-1606313564200-e75d5e30476c?w=600",
        "description": "Rich and fudgy chocolate brownie."
    },
    {
        "id": 9,
        "name": "Macarons",
        "category": "Desserts",
        "price": 200,
        "image": "https://images.unsplash.com/photo-1569864358642-9d1684040f43?w=600",
        "description": "Colourful French macarons."
    },
    {
        "id": 10,
        "name": "Fresh Bread",
        "category": "Bread",
        "price": 80,
        "image": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=600",
        "description": "Freshly baked soft bread."
    }
]

def get_products():
    return PRODUCTS

def get_product(product_id):
    return next((p for p in PRODUCTS if p["id"] == product_id), None)
'''

with open("products.py", "w") as f:
    f.write(products_code)

# ============================================================
# 3. AUTHENTICATION MODULE
# ============================================================

auth_code = r'''
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

auth = Blueprint("auth", __name__)

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 6:
            flash("Enter valid details. Password must have at least 6 characters.")
            return redirect(url_for("auth.register"))

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Registration successful! Please login.")

        except Exception:
            flash("Email already registered.")

        finally:
            conn.close()

        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("home"))

        flash("Invalid email or password.")

    return render_template("login.html")


@auth.route("/logout")
def logout():

    session.clear()
    return redirect(url_for("auth.login"))
'''

with open("auth.py", "w") as f:
    f.write(auth_code)

# ============================================================
# 4. CART MODULE
# ============================================================

cart_code = r'''
from flask import Blueprint, session, redirect, url_for, flash
from products import get_product

cart_bp = Blueprint("cart", __name__)

def get_cart_items():

    items = []
    total = 0

    cart = session.get("cart", {})

    for product_id, quantity in cart.items():

        product = get_product(int(product_id))

        if product:

            item = product.copy()
            item["quantity"] = quantity
            item["subtotal"] = product["price"] * quantity

            items.append(item)
            total += item["subtotal"]

    return items, total


@cart_bp.route("/add/<int:product_id>")
def add(product_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if not get_product(product_id):
        flash("Product not found.")
        return redirect(url_for("menu"))

    cart = session.get("cart", {})
    key = str(product_id)

    cart[key] = min(cart.get(key, 0) + 1, 50)

    session["cart"] = cart

    flash("Product added successfully!")

    return redirect(url_for("menu"))


@cart_bp.route("/increase/<int:product_id>")
def increase(product_id):

    cart = session.get("cart", {})
    key = str(product_id)

    if get_product(product_id):
        cart[key] = min(cart.get(key, 0) + 1, 50)

    session["cart"] = cart

    return redirect(url_for("view_cart"))


@cart_bp.route("/decrease/<int:product_id>")
def decrease(product_id):

    cart = session.get("cart", {})
    key = str(product_id)

    if key in cart:
        cart[key] -= 1

        if cart[key] <= 0:
            del cart[key]

    session["cart"] = cart

    return redirect(url_for("view_cart"))


@cart_bp.route("/remove/<int:product_id>")
def remove(product_id):

    cart = session.get("cart", {})
    cart.pop(str(product_id), None)

    session["cart"] = cart

    return redirect(url_for("view_cart"))
'''

with open("cart.py", "w") as f:
    f.write(cart_code)

# ============================================================
# 5. ORDER AND WHATSAPP PAYMENT MODULE
# ============================================================

orders_code = r'''
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import get_db
from cart import get_cart_items
from urllib.parse import quote
import json

orders_bp = Blueprint("orders", __name__)

# CHANGE THIS TO YOUR WHATSAPP BUSINESS NUMBER
WHATSAPP_NUMBER = "919876543210"


@orders_bp.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    items, total = get_cart_items()

    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("menu"))

    if request.method == "POST":

        customer = request.form.get("customer", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        payment = request.form.get("payment", "")

        if not customer or not address or not phone:
            flash("Please fill all details.")
            return redirect(url_for("orders.checkout"))

        if not phone.isdigit() or len(phone) != 10:
            flash("Enter a valid 10-digit phone number.")
            return redirect(url_for("orders.checkout"))

        if payment not in ["WhatsApp", "UPI via WhatsApp", "Cash on Delivery"]:
            flash("Select a valid payment method.")
            return redirect(url_for("orders.checkout"))

        conn = get_db()

        cursor = conn.execute("""
            INSERT INTO orders(
                user_id, customer, phone, address,
                items, total, payment, status
            )
            VALUES(?,?,?,?,?,?,?,?)
        """, (
            session["user_id"],
            customer,
            phone,
            address,
            json.dumps(items),
            total,
            payment,
            "Awaiting Confirmation"
        ))

        order_id = cursor.lastrowid

        conn.commit()
        conn.close()

        message = f"HELLO SWEET CRAVINGS BAKERY!\\n\\n"
        message += f"Order ID: {order_id}\\n"
        message += f"Customer: {customer}\\n"
        message += f"Phone: {phone}\\n"
        message += f"Address: {address}\\n\\n"
        message += "ORDER DETAILS:\\n"

        for item in items:
            message += (
                f"{item['name']} x {item['quantity']} "
                f"= Rs.{item['subtotal']}\\n"
            )

        message += f"\\nTOTAL: Rs.{total}\\n"
        message += f"PAYMENT METHOD: {payment}\\n"
        message += "\\nPlease share payment instructions and confirm my order."

        whatsapp_url = (
            f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(message)}"
        )

        session["cart"] = {}

        return redirect(whatsapp_url)

    return render_template(
        "checkout.html",
        items=items,
        total=total
    )


@orders_bp.route("/orders")
def my_orders():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()

    orders = conn.execute("""
        SELECT * FROM orders
        WHERE user_id=?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template("orders.html", orders=orders)
'''

with open("orders.py", "w") as f:
    f.write(orders_code)

# ============================================================
# 6. MAIN FLASK APPLICATION
# ============================================================

app_code = r'''
from flask import Flask, render_template, redirect, url_for, session
from database import init_db
from auth import auth
from products import get_products
from cart import cart_bp, get_cart_items
from orders import orders_bp

app = Flask(__name__)

app.secret_key = "change_this_to_a_long_random_secret_key"

app.register_blueprint(auth)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)

init_db()


@app.route("/")
def home():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    return render_template("home.html")


@app.route("/menu")
def menu():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    products = get_products()
    items, total = get_cart_items()

    categories = sorted(set(p["category"] for p in products))

    return render_template(
        "menu.html",
        products=products,
        categories=categories,
        cart_count=sum(i["quantity"] for i in items)
    )


@app.route("/cart")
def view_cart():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    items, total = get_cart_items()

    return render_template(
        "cart.html",
        items=items,
        total=total
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
'''

with open("app.py", "w") as f:
    f.write(app_code)

# ============================================================
# 7. BASE HTML PAGE
# ============================================================

base_html = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sweet Cravings Bakery</title>
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>

<body>

<header>
    <div class="logo">🍰 Sweet Cravings</div>

    {% if session.get('user_id') %}
    <nav>
        <a href="{{ url_for('home') }}">Home</a>
        <a href="{{ url_for('menu') }}">Menu</a>
        <a href="{{ url_for('view_cart') }}">Cart</a>
        <a href="{{ url_for('orders.my_orders') }}">My Orders</a>
        <a href="{{ url_for('auth.logout') }}">Logout</a>
    </nav>
    {% endif %}
</header>

{% for message in get_flashed_messages() %}
<div class="message">{{ message }}</div>
{% endfor %}

<main>
{% block content %}{% endblock %}
</main>

<footer>
<p>© 2026 Sweet Cravings Bakery</p>
<p>Freshly Baked With Love ❤️</p>
</footer>

<script src="{{ url_for('static', filename='js/script.js') }}"></script>

</body>
</html>
'''

with open("templates/base.html", "w") as f:
    f.write(base_html)

# ============================================================
# 8. LOGIN PAGE
# ============================================================

login_html = r'''
<!DOCTYPE html>
<html>
<head>
<title>Bakery Login</title>
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>

<body class="login-bg">

<div class="login-box">

<h1>🍰 Sweet Cravings</h1>
<h2>Welcome Back!</h2>
<p>Login to enjoy delicious bakery products.</p>

{% for message in get_flashed_messages() %}
<p class="error">{{ message }}</p>
{% endfor %}

<form method="POST">

<input type="email" name="email" placeholder="Email Address" required>

<input type="password" name="password" placeholder="Password" required>

<button type="submit">Login</button>

</form>

<p>Don't have an account?</p>

<a href="{{ url_for('auth.register') }}">Create Account</a>

</div>
</body>
</html>
'''

with open("templates/login.html", "w") as f:
    f.write(login_html)

# ============================================================
# 9. REGISTRATION PAGE
# ============================================================

register_html = r'''
<!DOCTYPE html>
<html>
<head>
<title>Bakery Registration</title>
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>

<body class="login-bg">

<div class="login-box">

<h1>🧁 Create Account</h1>

<p>Join Sweet Cravings Bakery!</p>

{% for message in get_flashed_messages() %}
<p class="error">{{ message }}</p>
{% endfor %}

<form method="POST">

<input type="text" name="name" placeholder="Your Name" required>

<input type="email" name="email" placeholder="Email Address" required>

<input type="password" name="password" placeholder="Password (minimum 6 characters)" minlength="6" required>

<button type="submit">Register</button>

</form>

<p>Already registered?</p>

<a href="{{ url_for('auth.login') }}">Login Here</a>

</div>

</body>
</html>
'''

with open("templates/register.html", "w") as f:
    f.write(register_html)

# ============================================================
# 10. HOME PAGE
# ============================================================

home_html = r'''
{% extends "base.html" %}

{% block content %}

<section class="hero">

<div class="hero-content">

<h1>Freshly Baked Happiness!</h1>

<h2>Welcome, {{ session.get('user_name') }} ❤️</h2>

<p>Delicious cakes, pastries, cookies and more!</p>

<a href="{{ url_for('menu') }}" class="btn">
Explore Our Menu
</a>

</div>

</section>

<section class="features">

<h2>Why Choose Sweet Cravings?</h2>

<div class="feature-grid">

<div class="feature">
<h3>🎂 Fresh Cakes</h3>
<p>Freshly baked cakes for every occasion.</p>
</div>

<div class="feature">
<h3>🍪 Quality Products</h3>
<p>Delicious products made with care.</p>
</div>

<div class="feature">
<h3>🚚 Easy Ordering</h3>
<p>Order online and confirm through WhatsApp.</p>
</div>

</div>

</section>

{% endblock %}
'''

with open("templates/home.html", "w") as f:
    f.write(home_html)

# ============================================================
# 11. MENU PAGE
# ============================================================

menu_html = r'''
{% extends "base.html" %}

{% block content %}

<section class="menu-section">

<h1>Our Bakery Menu 🧁</h1>

<p>Choose your favourite bakery products!</p>

<div class="filters">

<input type="text"
id="searchBox"
placeholder="Search products..."
onkeyup="filterProducts()">

<select id="categoryFilter" onchange="filterProducts()">
<option value="all">All Categories</option>

{% for category in categories %}
<option value="{{ category }}">{{ category }}</option>
{% endfor %}

</select>

</div>

<div class="products">

{% for product in products %}

<div class="product-card"
data-name="{{ product.name|lower }}"
data-category="{{ product.category }}">

<img src="{{ product.image }}" alt="{{ product.name }}"
onerror="this.src='https://placehold.co/400x250?text=Bakery+Product'">

<div class="product-info">

<h3>{{ product.name }}</h3>

<p>{{ product.description }}</p>

<p class="category">{{ product.category }}</p>

<h3 class="price">₹{{ product.price }}</h3>

<a href="{{ url_for('cart.add', product_id=product.id) }}" class="btn">
Add to Cart
</a>

</div>
</div>

{% endfor %}

</div>

<a href="{{ url_for('view_cart') }}" class="btn">
View Cart ({{ cart_count }})
</a>

</section>

{% endblock %}
'''

with open("templates/menu.html", "w") as f:
    f.write(menu_html)

# ============================================================
# 12. CART PAGE
# ============================================================

cart_html = r'''
{% extends "base.html" %}

{% block content %}

<section class="cart-section">

<h1>Shopping Cart 🛒</h1>

{% if items %}

{% for item in items %}

<div class="cart-item">

<img src="{{ item.image }}" alt="{{ item.name }}"
onerror="this.src='https://placehold.co/200x150?text=Product'">

<div>

<h3>{{ item.name }}</h3>

<p>Price: ₹{{ item.price }}</p>

<p>Quantity: {{ item.quantity }}</p>

<p>Subtotal: ₹{{ item.subtotal }}</p>

<a href="{{ url_for('cart.increase', product_id=item.id) }}">➕</a>

<a href="{{ url_for('cart.decrease', product_id=item.id) }}">➖</a>

<a href="{{ url_for('cart.remove', product_id=item.id) }}">Remove</a>

</div>

</div>

{% endfor %}

<h2>Total Amount: ₹{{ total }}</h2>

<a href="{{ url_for('orders.checkout') }}" class="btn">
Proceed to Checkout
</a>

{% else %}

<h2>Your cart is empty!</h2>

<a href="{{ url_for('menu') }}" class="btn">
Explore Menu
</a>

{% endif %}

</section>

{% endblock %}
'''

with open("templates/cart.html", "w") as f:
    f.write(cart_html)

# ============================================================
# 13. CHECKOUT PAGE
# ============================================================

checkout_html = r'''
{% extends "base.html" %}

{% block content %}

<section class="checkout-section">

<h1>Checkout & Payment 💳</h1>

<h2>Order Summary</h2>

{% for item in items %}

<p>{{ item.name }} x {{ item.quantity }} = ₹{{ item.subtotal }}</p>

{% endfor %}

<h2>Total Amount: ₹{{ total }}</h2>

<form method="POST" id="checkoutForm">

<h3>Delivery Details</h3>

<input type="text" name="customer"
placeholder="Customer Name" required>

<input type="tel" name="phone"
placeholder="10 Digit Mobile Number"
pattern="[0-9]{10}" maxlength="10" required>

<textarea name="address"
placeholder="Full Delivery Address"
required></textarea>

<h3>Select Payment Method</h3>

<label class="payment-option">
<input type="radio" name="payment" value="WhatsApp" required>
WhatsApp Payment
</label>

<label class="payment-option">
<input type="radio" name="payment" value="UPI via WhatsApp">
UPI Payment via WhatsApp
</label>

<label class="payment-option">
<input type="radio" name="payment" value="Cash on Delivery">
Cash on Delivery
</label>

<button type="submit" class="btn">
Confirm Order & Continue
</button>

</form>

</section>

{% endblock %}
'''

with open("templates/checkout.html", "w") as f:
    f.write(checkout_html)

# ============================================================
# 14. MY ORDERS PAGE
# ============================================================

orders_html = r'''
{% extends "base.html" %}

{% block content %}

<section class="orders-section">

<h1>My Orders 📦</h1>

{% if orders %}

{% for order in orders %}

<div class="order-card">

<h3>Order #{{ order.id }}</h3>

<p>Customer: {{ order.customer }}</p>

<p>Phone: {{ order.phone }}</p>

<p>Total: ₹{{ order.total }}</p>

<p>Payment: {{ order.payment }}</p>

<p>Status: {{ order.status }}</p>

<p>Date: {{ order.created_at }}</p>

</div>

{% endfor %}

{% else %}

<h2>No orders found.</h2>

<a href="{{ url_for('menu') }}" class="btn">
Start Shopping
</a>

{% endif %}

</section>

{% endblock %}
'''

with open("templates/orders.html", "w") as f:
    f.write(orders_html)

# ============================================================
# 15. CSS DESIGN
# ============================================================

css_code = r'''
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    font-family: Arial, sans-serif;
}

body {
    background: #fff8f5;
    color: #49332e;
}

header {
    background: #8e354b;
    color: white;
    padding: 20px 5%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 15px;
}

.logo {
    font-size: 25px;
    font-weight: bold;
}

nav {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
}

nav a {
    color: white;
    text-decoration: none;
    font-weight: bold;
}

nav a:hover {
    color: #ffd7df;
}

main {
    min-height: 75vh;
}

.hero {
    min-height: 440px;
    background:
    linear-gradient(rgba(40,10,15,.45),rgba(40,10,15,.45)),
    url("https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=1400");
    background-size: cover;
    background-position: center;
    display: flex;
    align-items: center;
    padding: 50px;
    color: white;
}

.hero-content {
    max-width: 600px;
}

.hero h1 {
    font-size: 45px;
    margin-bottom: 20px;
}

.hero h2 {
    margin-bottom: 15px;
}

.hero p {
    font-size: 18px;
    margin-bottom: 25px;
}

.btn, button {
    display: inline-block;
    background: #a83f58;
    color: white;
    padding: 12px 22px;
    border: none;
    border-radius: 7px;
    text-decoration: none;
    cursor: pointer;
    font-weight: bold;
}

.btn:hover, button:hover {
    background: #76283c;
}

.features, .menu-section, .cart-section,
.checkout-section, .orders-section {
    padding: 45px 5%;
    text-align: center;
}

.features h2 {
    margin-bottom: 25px;
}

.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(200px,1fr));
    gap: 20px;
}

.feature {
    background: white;
    padding: 30px;
    border-radius: 12px;
    box-shadow: 0 3px 12px #ddd;
}

.feature h3 {
    margin-bottom: 15px;
}

.filters {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin: 25px auto;
    max-width: 700px;
}

.filters input, .filters select {
    width: 50%;
    padding: 12px;
}

input, textarea, select {
    padding: 13px;
    margin: 10px 0;
    border: 1px solid #d5b7bd;
    border-radius: 6px;
    font-size: 15px;
}

.products {
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(230px,1fr));
    gap: 25px;
    margin: 30px 0;
}

.product-card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 3px 15px #ddd;
    transition: .3s;
}

.product-card:hover {
    transform: translateY(-5px);
}

.product-card img {
    width: 100%;
    height: 210px;
    object-fit: cover;
}

.product-info {
    padding: 20px;
}

.product-info h3, .product-info p {
    margin-bottom: 12px;
}

.category {
    color: #a83f58;
    font-weight: bold;
}

.price {
    color: #8e354b;
}

.login-bg {
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    background: linear-gradient(135deg,#f7b9c5,#fff1e8);
    padding: 20px;
}

.login-box {
    width: 100%;
    max-width: 420px;
    background: white;
    padding: 35px;
    border-radius: 15px;
    text-align: center;
    box-shadow: 0 5px 25px #c78d9b;
}

.login-box h1 {
    color: #a83f58;
    margin-bottom: 20px;
}

.login-box h2, .login-box p {
    margin-bottom: 15px;
}

.login-box input, .login-box button {
    width: 100%;
}

.login-box a {
    color: #a83f58;
    font-weight: bold;
}

.error {
    color: red;
    margin: 10px;
}

.message {
    text-align: center;
    padding: 12px;
    color: #8e354b;
    font-weight: bold;
}

.cart-item {
    display: flex;
    align-items: center;
    gap: 20px;
    background: white;
    padding: 20px;
    margin: 15px auto;
    max-width: 650px;
    text-align: left;
    border-radius: 10px;
    box-shadow: 0 3px 10px #ddd;
}

.cart-item img {
    width: 120px;
    height: 110px;
    object-fit: cover;
    border-radius: 8px;
}

.cart-item a {
    color: #a83f58;
    margin-right: 12px;
    font-weight: bold;
}

.checkout-section form {
    max-width: 500px;
    margin: 25px auto;
    background: white;
    padding: 25px;
    border-radius: 12px;
    box-shadow: 0 3px 12px #ddd;
}

.checkout-section input:not([type="radio"]),
.checkout-section textarea,
.checkout-section button {
    width: 100%;
}

.payment-option {
    display: block;
    text-align: left;
    padding: 10px;
    margin: 10px 0;
}

.payment-option input {
    width: auto;
}

.order-card {
    background: white;
    padding: 25px;
    margin: 20px auto;
    max-width: 600px;
    border-radius: 10px;
    box-shadow: 0 3px 12px #ddd;
    text-align: left;
}

.order-card p {
    margin-top: 10px;
}

footer {
    background: #8e354b;
    color: white;
    padding: 25px;
    text-align: center;
    margin-top: 40px;
}

footer p {
    margin: 7px;
}

@media(max-width:600px) {

    header {
        flex-direction: column;
        text-align: center;
    }

    nav {
        justify-content: center;
        gap: 12px;
    }

    .hero {
        padding: 30px 20px;
    }

    .hero h1 {
        font-size: 32px;
    }

    .filters {
        flex-direction: column;
    }

    .filters input, .filters select {
        width: 100%;
    }

    .cart-item {
        flex-direction: column;
        text-align: center;
    }
}
'''

with open("static/css/style.css", "w") as f:
    f.write(css_code)

# ============================================================
# 16. JAVASCRIPT
# ============================================================

js_code = r'''
function filterProducts() {

    let search = document.getElementById("searchBox");
    let category = document.getElementById("categoryFilter");

    if (!search || !category) return;

    let searchValue = search.value.toLowerCase();
    let categoryValue = category.value;

    let products = document.querySelectorAll(".product-card");

    products.forEach(function(product) {

        let name = product.dataset.name;
        let productCategory = product.dataset.category;

        let matchesSearch = name.includes(searchValue);

        let matchesCategory =
            categoryValue === "all" ||
            productCategory === categoryValue;

        product.style.display =
            matchesSearch && matchesCategory ? "" : "none";

    });
}
'''

with open("static/js/script.js", "w") as f:
    f.write(js_code)

# ============================================================
# 17. START FLASK SERVER
# ============================================================

import app

def run_server():
    app.app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )

server = threading.Thread(target=run_server, daemon=True)
server.start()

time.sleep(3)

print("=" * 55)
print(" SWEET CRAVINGS BAKERY WEBSITE")
print("=" * 55)
print("Website is running successfully!")
print("Open the link below to access your website.")

website_url = output.eval_js(
    "google.colab.kernel.proxyPort(5000)"
)

print(website_url)

print("=" * 55)
print("All project modules and frontend pages created.")
print("=" * 55)
