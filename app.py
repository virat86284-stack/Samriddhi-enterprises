import os
import hmac
import logging
from functools import wraps

from flask import (
    Flask, render_template_string, request,
    redirect, url_for, session
)
from supabase import create_client

# ---------------- APP SETTINGS ----------------

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

logging.basicConfig(level=logging.INFO)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

supabase = None


# ---------------- DATABASE ----------------

def get_db():
    global supabase

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("SUPABASE_URL or SUPABASE_KEY is missing.")

    if supabase is None:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    return supabase


def get_products():
    result = (
        get_db()
        .table("products")
        .select("*")
        .order("id")
        .execute()
    )
    return result.data or []


# ---------------- ADMIN SECURITY ----------------

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return function(*args, **kwargs)
    return wrapper


# ---------------- HOMEPAGE ----------------

HOME_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Samriddhi Enterprises</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f5f7fb;
            color: #222;
        }
        header {
            background: #123d35;
            color: white;
            padding: 24px 15px;
            text-align: center;
        }
        nav {
            background: #092c27;
            padding: 12px;
            text-align: center;
        }
        nav a {
            color: white;
            text-decoration: none;
            margin: 10px;
        }
        .hero {
            text-align: center;
            padding: 45px 15px;
            background: #e2f2eb;
        }
        .hero h2 {
            color: #123d35;
        }
        .products {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 18px;
            padding: 20px;
            max-width: 1100px;
            margin: auto;
        }
        .product {
            background: white;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 3px 12px #0001;
            text-align: center;
        }
        .product img {
            width: 100%;
            height: 170px;
            object-fit: contain;
        }
        .product h3 {
            color: #123d35;
        }
        .contact {
            background: #e2f2eb;
            text-align: center;
            padding: 25px;
        }
        footer {
            background: #092c27;
            color: white;
            text-align: center;
            padding: 18px;
        }
        .btn {
            display: inline-block;
            background: #16734f;
            color: white;
            padding: 10px 18px;
            border-radius: 6px;
            text-decoration: none;
        }
    </style>
</head>
<body>

<header>
    <h1>Samriddhi Enterprises</h1>
    <p>Quality Products. Trusted Service.</p>
</header>

<nav>
    <a href="/">Home</a>
    <a href="#products">Products</a>
    <a href="#contact">Contact</a>
</nav>

<section class="hero">
    <h2>Welcome to Samriddhi Enterprises</h2>
    <p>Explore our range of products.</p>
    <a class="btn" href="#products">Explore Products</a>
</section>

<h2 id="products" style="text-align:center;">Our Products</h2>

<section class="products">
    {% for p in products %}
    <div class="product">
        {% if p.image_url %}
        <img src="{{ p.image_url }}" alt="{{ p.name }}">
        {% else %}
        <div style="font-size:65px;padding:35px;">📦</div>
        {% endif %}

        <h3>{{ p.name }}</h3>
        <p>{{ p.category or "" }}</p>
        <p>{{ p.description or "" }}</p>
        <p><b>Price: ₹{{ p.price }}</b></p>
        <a class="btn" href="{{ url_for('enquiry', product=p.name) }}">
            Enquire Now
        </a>
    </div>
    {% else %}
    <p>No products available yet.</p>
    {% endfor %}
</section>

<section class="contact" id="contact">
    <h2>Contact Us</h2>
    <p>For product enquiries, contact Samriddhi Enterprises.</p>
    <p>Please use the enquiry option on a product.</p>
</section>

<footer>
    <p>© Samriddhi Enterprises</p>
    <a href="/admin/login" style="color:white;">Admin Login</a>
</footer>

</body>
</html>
"""


# ---------------- ENQUIRY PAGE ----------------

ENQUIRY_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Product Enquiry</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body style="font-family:Arial;padding:25px;">
    <h2>Product Enquiry</h2>
    <p>Selected product: <b>{{ product }}</b></p>

    <form action="/send" method="POST">
        <input type="hidden" name="product" value="{{ product }}">
        <p><input name="name" placeholder="Your name" required></p>
        <p><input name="phone" placeholder="Your phone number" required></p>
        <p><textarea name="message" placeholder="Your message"></textarea></p>
        <button type="submit">Submit Enquiry</button>
    </form>

    <p><a href="/">Return to website</a></p>
</body>
</html>
"""


# ---------------- LOGIN PAGE ----------------

LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Admin Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body style="font-family:Arial;background:#f1f5f4;padding:30px;">
    <div style="max-width:350px;margin:50px auto;background:white;padding:25px;border-radius:12px;">
        <h2>Admin Login</h2>

        {% if error %}
        <p style="color:red;">{{ error }}</p>
        {% endif %}

        <form method="POST">
            <input
                type="password"
                name="password"
                placeholder="Admin password"
                required
                style="width:95%;padding:12px;margin:12px 0;"
            >
            <button
                type="submit"
                style="padding:12px;width:100%;background:#16734f;color:white;border:0;"
            >
                Login
            </button>
        </form>

        <p><a href="/">Back to website</a></p>
    </div>
</body>
</html>
"""


# ---------------- ADMIN DASHBOARD ----------------

ADMIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Admin Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial;
            background: #f2f5f4;
            padding: 15px;
        }
        .container {
            max-width: 850px;
            margin: auto;
        }
        .panel {
            background: white;
            padding: 18px;
            margin-bottom: 20px;
            border-radius: 10px;
        }
        input, textarea {
            box-sizing: border-box;
            width: 100%;
            padding: 11px;
            margin: 7px 0;
        }
        button {
            padding: 10px 15px;
            background: #16734f;
            color: white;
            border: 0;
            border-radius: 5px;
            cursor: pointer;
        }
        .delete {
            background: #c62828;
        }
    </style>
</head>
<body>
<div class="container">

    <h1>Admin Dashboard</h1>
    <p>Manage your website products here.</p>
    <p><a href="/" target="_blank">View Website</a> |
       <a href="/admin/logout">Logout</a></p>

    <div class="panel">
        <h2>Add New Product</h2>

        <form action="/admin/add" method="POST">
            <input name="name" placeholder="Product name" required>
            <input name="price" type="number" min="0" step="0.01" placeholder="Price">
            <input name="category" placeholder="Category">
            <textarea name="description" placeholder="Product description"></textarea>
            <input name="image_url" type="url" placeholder="Product image URL">

            <button type="submit">Add Product</button>
        </form>
    </div>

    <h2>Existing Products</h2>

    {% for p in products %}
    <div class="panel">
        <h3>{{ p.name }}</h3>

        <form action="/admin/edit/{{ p.id }}" method="POST">
            <input name="name" value="{{ p.name }}" required>
            <input name="price" type="number" min="0" step="0.01"
                   value="{{ p.price or 0 }}">
            <input name="category" value="{{ p.category or '' }}">
            <textarea name="description">{{ p.description or '' }}</textarea>
            <input name="image_url" type="url"
                   value="{{ p.image_url or '' }}"
                   placeholder="Product image URL">

            <button type="submit">Save Changes</button>
        </form>

        <form action="/admin/delete/{{ p.id }}" method="POST"
              onsubmit="return confirm('Delete this product?');">
            <button class="delete" type="submit">Delete Product</button>
        </form>
    </div>
    {% else %}
    <div class="panel">
        <p>No products added yet. Use the form above to add your first product.</p>
    </div>
    {% endfor %}

</div>
</body>
</html>
"""


# ---------------- WEBSITE ROUTES ----------------

@app.route("/")
def home():
    try:
        products = get_products()
    except Exception:
        app.logger.exception("HOMEPAGE DATABASE ERROR")
        products = []

    return render_template_string(HOME_HTML, products=products)


@app.route("/enquiry")
def enquiry():
    return render_template_string(
        ENQUIRY_HTML,
        product=request.args.get("product", "")
    )


@app.route("/send", methods=["POST"])
def send():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    product = request.form.get("product", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not phone:
        return "Please enter your name and phone number.", 400

    app.logger.info(
        "Enquiry received for product: %s",
        product
    )

    return """
    <h2>Thank you!</h2>
    <p>Your enquiry form was submitted.</p>
    <a href="/">Return to website</a>
    """


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = ""

    if request.method == "POST":
        if not ADMIN_PASSWORD:
            error = "Admin password is not configured."
        elif hmac.compare_digest(
            request.form.get("password", ""),
            ADMIN_PASSWORD
        ):
            session.clear()
            session["admin"] = True
            return redirect(url_for("admin"))
        else:
            error = "Incorrect password."

    return render_template_string(LOGIN_HTML, error=error)


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin", methods=["GET"])
@admin_required
def admin():
    try:
        products = get_products()
        return render_template_string(
            ADMIN_HTML,
            products=products
        )

    except Exception:
        app.logger.exception("ADMIN DATABASE ERROR")
        return "Database error. Check Render Runtime Logs.", 500


# ---------------- ADD PRODUCT ----------------

@app.route("/admin/add", methods=["POST"])
@admin_required
def admin_add():
    try:
        name = request.form.get("name", "").strip()
        price = float(request.form.get("price") or 0)

        if not name:
            return "Product name is required.", 400

        if price < 0:
            return "Price cannot be negative.", 400

        data = {
            "name": name,
            "price": price,
            "category": request.form.get("category", "").strip(),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip()
        }

        get_db().table("products").insert(data).execute()

        return redirect(url_for("admin"))

    except Exception:
        app.logger.exception("ADD PRODUCT ERROR")
        return "Could not add product. Check Render Runtime Logs.", 500


# ---------------- EDIT PRODUCT ----------------

@app.route("/admin/edit/<int:product_id>", methods=["POST"])
@admin_required
def admin_edit(product_id):
    try:
        name = request.form.get("name", "").strip()
        price = float(request.form.get("price") or 0)

        if not name:
            return "Product name is required.", 400

        if price < 0:
            return "Price cannot be negative.", 400

        data = {
            "name": name,
            "price": price,
            "category": request.form.get("category", "").strip(),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip()
        }

        get_db().table("products").update(data).eq(
            "id", product_id
        ).execute()

        return redirect(url_for("admin"))

    except Exception:
        app.logger.exception("EDIT PRODUCT ERROR")
        return "Could not update product. Check Render Runtime Logs.", 500


# ---------------- DELETE PRODUCT ----------------

@app.route("/admin/delete/<int:product_id>", methods=["POST"])
@admin_required
def admin_delete(product_id):
    try:
        get_db().table("products").delete().eq(
            "id", product_id
        ).execute()

        return redirect(url_for("admin"))

    except Exception:
        app.logger.exception("DELETE PRODUCT ERROR")
        return "Could not delete product. Check Render Runtime Logs.", 500


# ---------------- START APP ----------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
