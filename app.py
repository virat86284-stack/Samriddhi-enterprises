import os
import hmac
import logging
from functools import wraps
from urllib.parse import urlparse

from flask import (
    Flask, request, redirect, url_for, session,
    render_template_string, flash
)
from supabase import create_client


# =====================================================
# 1. APP SETTINGS
# =====================================================

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing from Render environment variables.")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=True,
    MAX_CONTENT_LENGTH=2 * 1024 * 1024
)

logging.basicConfig(level=logging.INFO)

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

# Correct accidental REST endpoint suffix if present.
if SUPABASE_URL.endswith("/rest/v1"):
    SUPABASE_URL = SUPABASE_URL[:-8]

supabase = None


# =====================================================
# 2. DATABASE CONNECTION
# =====================================================

def get_db():
    global supabase

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "SUPABASE_URL or SUPABASE_KEY is missing."
        )

    if supabase is None:
        parsed = urlparse(SUPABASE_URL)

        if parsed.scheme != "https" or not parsed.netloc:
            raise RuntimeError("SUPABASE_URL is invalid.")

        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

    return supabase


def database_error_message(error):
    app.logger.exception("DATABASE OPERATION FAILED")
    # Do not expose credentials or connection details to visitors.
    return "Database operation failed. Check Render Runtime Logs."


# =====================================================
# 3. ORIGINAL WEBSITE PRODUCTS
# =====================================================

DEFAULT_PRODUCTS = [
    {
        "id": None,
        "name": "MAS Glass Cleaner",
        "category": "Cleaning Products",
        "description": "Quality glass cleaning product.",
        "price": "",
        "image_url": "",
        "icon": "🧴"
    },
    {
        "id": None,
        "name": "MAS Detergent",
        "category": "Laundry Care",
        "description": "Quality detergent for everyday laundry.",
        "price": "",
        "image_url": "",
        "icon": "🫧"
    },
    {
        "id": None,
        "name": "MAS Hand Wash",
        "category": "Personal Care",
        "description": "Hand wash for everyday personal care.",
        "price": "",
        "image_url": "",
        "icon": "🧼"
    },
    {
        "id": None,
        "name": "MAS Ayush Immunity Syrup",
        "category": "Ayurvedic Care",
        "description": "Ayurvedic care product.",
        "price": "",
        "image_url": "",
        "icon": "🌿"
    },
    {
        "id": None,
        "name": "MAS Herbal Chyawanprash",
        "category": "Ayurvedic Care",
        "description": "Herbal wellness product.",
        "price": "",
        "image_url": "",
        "icon": "🍃"
    },
    {
        "id": None,
        "name": "MAS Herbal Pain Relief Oil",
        "category": "Herbal Care",
        "description": "Herbal care product.",
        "price": "",
        "image_url": "",
        "icon": "🌱"
    }
]


def get_database_products():
    response = (
        get_db()
        .table("products")
        .select("id,created_at,name,price,description,category,image_url")
        .order("created_at", desc=True)
        .execute()
    )
    return response.data or []


def get_website_products():
    database_products = get_database_products()

    products = [dict(item) for item in DEFAULT_PRODUCTS]

    for item in database_products:
        products.insert(0, {
            "id": item.get("id"),
            "name": item.get("name") or "",
            "category": item.get("category") or "",
            "description": item.get("description") or "",
            "price": item.get("price") or "",
            "image_url": item.get("image_url") or "",
            "icon": "📦"
        })

    return products


# =====================================================
# 4. CUSTOMER ENQUIRIES
# =====================================================

def get_database_inquiries():
    response = (
        get_db()
        .table("inquiries")
        .select(
            "id,created_at,name,shop,phone,product,quantity,message,inquiry_status"
        )
        .order("created_at", desc=True)
        .execute()
    )

    return response.data or []


# =====================================================
# 5. WEBSITE DESIGN
# =====================================================

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification"
content="is3pG6yRMpg6earNRQIgma-nm3wiiut7ZFlGVCoxyr4">
<title>SAMRIDDHI ENTERPRISES | Wholesale Supplier</title>

<style>
* {box-sizing:border-box; scroll-behavior:smooth;}
body {
    margin:0;
    font-family:Arial,sans-serif;
    color:#222;
    background:#f7f9fc;
}
.topbar {
    background:#102c55;
    color:white;
    padding:10px;
    text-align:center;
    font-size:13px;
}
header {
    background:white;
    padding:18px 6%;
    display:flex;
    align-items:center;
    justify-content:space-between;
    flex-wrap:wrap;
    box-shadow:0 2px 8px #00000012;
}
.logo {
    font-size:25px;
    font-weight:bold;
    color:#1454a0;
}
.logo span {color:#f28b20;}
.tagline {font-size:12px;color:#666;margin-top:4px;}
nav {display:flex;gap:20px;flex-wrap:wrap;}
nav a {
    text-decoration:none;
    color:#17375e;
    font-weight:bold;
}
.hero {
    background:linear-gradient(90deg,#102c55dd,#1454a099),
    url('/static/mas_products.jpg') center/cover;
    min-height:340px;
    display:flex;
    align-items:center;
    padding:50px 8%;
    color:white;
}
.hero h1 {font-size:clamp(30px,5vw,48px);margin:0 0 15px;}
.hero p {font-size:17px;line-height:1.6;max-width:550px;}
.section {padding:55px 7%;}
.section h2 {
    text-align:center;
    color:#153d70;
    margin-bottom:30px;
}
.features {
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
    gap:16px;
}
.feature {
    background:white;
    padding:24px;
    border-radius:12px;
    text-align:center;
    box-shadow:0 3px 14px #0000000c;
    font-weight:bold;
}
.products {
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:20px;
}
.product {
    background:white;
    padding:22px;
    border-radius:12px;
    text-align:center;
    box-shadow:0 3px 14px #0000000c;
}
.product img {
    width:100%;
    height:150px;
    object-fit:contain;
}
.product .icon {font-size:45px;}
.product h3 {color:#17477f;}
.category {color:#777;font-size:13px;}
.price {font-weight:bold;color:#e27a15;}
.btn {
    display:inline-block;
    background:#f28b20;
    color:white;
    padding:12px 20px;
    border-radius:6px;
    text-decoration:none;
    font-weight:bold;
    border:0;
    cursor:pointer;
}
.about {
    background:white;
    border-radius:12px;
    padding:28px;
    line-height:1.8;
}
.contact {
    background:#102c55;
    color:white;
    text-align:center;
    padding:40px 15px;
}
.contact a {color:white;}
footer {
    background:#081d39;
    color:white;
    text-align:center;
    padding:22px;
    font-size:13px;
}
@media(max-width:600px) {
    header {justify-content:center;gap:15px;}
    nav {justify-content:center;}
    .hero {min-height:300px;}
}
</style>
</head>

<body>

<div class="topbar">
Wholesale Supplier • Laxmanpur Block, Pratapgarh, Uttar Pradesh
</div>

<header>
<div>
<div class="logo">SAMRIDDHI <span>ENTERPRISES</span></div>
<div class="tagline">Grow Together...</div>
</div>
<nav>
<a href="/">Home</a>
<a href="#products">Products</a>
<a href="#about">About</a>
<a href="#contact">Contact</a>
<a href="/enquiry">Enquiry</a>
</nav>
</header>

<section class="hero">
<div>
<h1>Welcome to Samriddhi Enterprises</h1>
<p>Your trusted wholesale supplier for quality cleaning,
home care, personal care and herbal products.</p>
<a href="#products" class="btn">Explore Products</a>
</div>
</section>

<section class="section">
<div class="features">
<div class="feature">✓<br>Genuine Products</div>
<div class="feature">₹<br>Wholesale Pricing</div>
<div class="feature">★<br>Reliable Service</div>
<div class="feature">🤝<br>Business Partnership</div>
</div>
</section>

<section class="section" id="products">
<h2>Our Products</h2>
<div class="products">
{% for p in products %}
<div class="product">
{% if p.image_url %}
<img src="{{ p.image_url }}" alt="{{ p.name }}"
onerror="this.style.display='none'">
{% else %}
<div class="icon">{{ p.icon }}</div>
{% endif %}
<h3>{{ p.name }}</h3>
<div class="category">{{ p.category }}</div>
<p>{{ p.description }}</p>
{% if p.price %}
<div class="price">₹{{ p.price }}</div>
{% endif %}
<a class="btn"
href="/enquiry?product={{ p.name|urlencode }}">
Enquire Now
</a>
</div>
{% endfor %}
</div>
</section>

<section class="section" id="about">
<h2>About Us</h2>
<div class="about">
Samriddhi Enterprises is a wholesale supplier associated with
MAS Marketing Multi Services. We offer cleaning, home care,
personal care and herbal products. Our aim is to provide
quality products and reliable service while helping businesses
grow together.
<br><br>
<strong>Address:</strong> Laxmanpur Block, Pratapgarh,
Uttar Pradesh, India.
</div>
</section>

<section class="contact" id="contact">
<h2>Contact Us</h2>
<p>For wholesale enquiries and business partnerships</p>
<p><a href="https://wa.me/918127749197?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">WhatsApp: 8127749197</a></p>
<p><a href="https://wa.me/919198866377?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">WhatsApp: 9198866377</a></p>
<a href="/enquiry" class="btn">Send Enquiry</a>
</section>

<footer>
<strong>SAMRIDDHI ENTERPRISES</strong><br>
Powered by MAS Marketing Multi Services<br>
© 2026 Samriddhi Enterprises
</footer>

</body>
</html>
"""


# =====================================================
# 6. ENQUIRY FORM
# =====================================================

FORM = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wholesale Enquiry | Samriddhi Enterprises</title>
<style>
body{font-family:Arial;background:#f2f5fa;padding:20px;}
.box{max-width:520px;margin:30px auto;background:white;
padding:25px;border-radius:12px;box-shadow:0 3px 15px #0001;}
h2{color:#17477f;text-align:center;}
input,textarea,select{width:100%;padding:12px;margin:9px 0;
border:1px solid #ccc;border-radius:6px;font-size:15px;}
button{background:#f28b20;color:white;border:0;padding:13px;
width:100%;border-radius:6px;font-weight:bold;font-size:16px;}
a{color:#17477f;}
</style>
</head>
<body>
<div class="box">
<h2>Wholesale Enquiry</h2>
{% with messages = get_flashed_messages() %}
{% for message in messages %}
<p>{{ message }}</p>
{% endfor %}
{% endwith %}
<form method="POST" action="/send">
<input name="name" placeholder="Your Name" required maxlength="150">
<input name="shop" placeholder="Shop / Business Name" maxlength="150">
<input name="phone" placeholder="Phone Number" required maxlength="30">
<input name="product" placeholder="Product Name"
value="{{ product }}" maxlength="200">
<input name="quantity" placeholder="Required Quantity" maxlength="100">
<textarea name="message" placeholder="Your Message" rows="4"
maxlength="2000"></textarea>
<button type="submit">Submit Enquiry</button>
</form>
<p><a href="/">← Back to Home</a></p>
</div>
</body>
</html>
"""


# =====================================================
# 7. ADMIN LOGIN
# =====================================================

LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Admin Login</title>
<style>
body{font-family:Arial;background:#edf2f8;padding:20px;}
.box{max-width:380px;margin:80px auto;background:white;
padding:28px;border-radius:12px;}
input,button{width:100%;padding:13px;margin:10px 0;}
button{background:#17477f;color:white;border:0;border-radius:6px;}
</style>
</head>
<body>
<div class="box">
<h2>Admin Login</h2>
{% with messages = get_flashed_messages() %}
{% for message in messages %}<p>{{ message }}</p>{% endfor %}
{% endwith %}
<form method="POST">
<input type="password" name="password"
placeholder="Admin Password" required>
<button type="submit">Login</button>
</form>
<a href="/">Back to Website</a>
</div>
</body>
</html>
"""


# =====================================================
# 8. ADMIN DASHBOARD
# =====================================================

ADMIN_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Samriddhi Admin Dashboard</title>
<style>
body{font-family:Arial;background:#f1f4f8;margin:0;padding:20px;}
.wrap{max-width:1100px;margin:auto;}
.card{background:white;padding:20px;border-radius:10px;
margin-bottom:22px;box-shadow:0 2px 10px #0001;overflow-wrap:anywhere;}
input,textarea,select{width:100%;padding:11px;margin:7px 0;
border:1px solid #ccc;border-radius:5px;box-sizing:border-box;}
button,.btn{padding:10px 15px;background:#17477f;color:white;
border:0;border-radius:5px;text-decoration:none;cursor:pointer;}
.delete{background:#c62828;}
table{width:100%;border-collapse:collapse;min-width:650px;}
td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left;}
.tablewrap{overflow-x:auto;}
a{color:#17477f;}
</style>
</head>
<body>
<div class="wrap">

<h1>Samriddhi Enterprises Admin</h1>
<p><a href="/">View Website</a> |
<a href="/admin/logout">Logout</a></p>

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<p>{{ message }}</p>
{% endfor %}
{% endwith %}

<div class="card">
<h2>Add New Product</h2>
<form method="POST" action="/admin/add">
<input name="name" placeholder="Product Name" required maxlength="200">
<input name="category" placeholder="Category" maxlength="150">
<input name="price" placeholder="Price" maxlength="50">
<input name="image_url" type="url" placeholder="Image URL" maxlength="2000">
<textarea name="description" placeholder="Description"></textarea>
<button type="submit">Add Product</button>
</form>
</div>

<div class="card">
<h2>Products</h2>
<div class="tablewrap">
<table>
<tr><th>Name</th><th>Price</th><th>Category</th><th>Actions</th></tr>
{% for p in products %}
<tr>
<td>{{ p.name }}</td>
<td>{{ p.price }}</td>
<td>{{ p.category }}</td>
<td>
{% if p.id is not none %}
<a href="/admin/edit/{{ p.id }}">Edit</a>
<form method="POST" action="/admin/delete/{{ p.id }}"
style="display:inline">
<button class="delete" type="submit"
onclick="return confirm('Delete this product?')">Delete</button>
</form>
{% else %}
Default product
{% endif %}
</td>
</tr>
{% endfor %}
</table>
</div>
</div>

<div class="card">
<h2>Customer Enquiries</h2>
<div class="tablewrap">
<table>
<tr>
<th>Date</th><th>Name</th><th>Shop</th><th>Phone</th>
<th>Product</th><th>Quantity</th><th>Message</th><th>Status</th>
</tr>
{% for q in inquiries %}
<tr>
<td>{{ q.created_at }}</td>
<td>{{ q.name }}</td>
<td>{{ q.shop }}</td>
<td>{{ q.phone }}</td>
<td>{{ q.product }}</td>
<td>{{ q.quantity }}</td>
<td>{{ q.message }}</td>
<td>
<form method="POST"
action="/admin/inquiry-status/{{ q.id }}">
<select name="inquiry_status">
{% for status in ['New','Contacted','Completed'] %}
<option value="{{ status }}"
{% if q.inquiry_status == status %}selected{% endif %}>
{{ status }}
</option>
{% endfor %}
</select>
<button type="submit">Save</button>
</form>
<form method="POST"
action="/admin/inquiry-delete/{{ q.id }}">
<button class="delete" type="submit"
onclick="return confirm('Delete this enquiry?')">
Delete
</button>
</form>
</td>
</tr>
{% else %}
<tr><td colspan="8">No enquiries received yet.</td></tr>
{% endfor %}
</table>
</div>
</div>

</div>
</body>
</html>
"""


# =====================================================
# 9. EDIT PRODUCT PAGE
# =====================================================

EDIT_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Edit Product</title>
<style>
body{font-family:Arial;background:#f1f4f8;padding:20px;}
.box{max-width:500px;margin:auto;background:white;padding:25px;
border-radius:10px;}
input,textarea{width:100%;padding:12px;margin:8px 0;
box-sizing:border-box;}
button{padding:12px;background:#17477f;color:white;border:0;}
</style>
</head>
<body>
<div class="box">
<h2>Edit Product</h2>
<form method="POST">
<input name="name" value="{{ p.name }}" required>
<input name="category" value="{{ p.category }}">
<input name="price" value="{{ p.price }}">
<input name="image_url" type="url" value="{{ p.image_url }}">
<textarea name="description">{{ p.description }}</textarea>
<button type="submit">Save Changes</button>
</form>
<p><a href="/admin">Back to Admin</a></p>
</div>
</body>
</html>
"""


# =====================================================
# 10. ADMIN AUTHENTICATION
# =====================================================

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return function(*args, **kwargs)
    return wrapper


# =====================================================
# 11. HOME PAGE
# =====================================================

@app.route("/")
def home():
    try:
        products = get_website_products()
        return render_template_string(HTML, products=products)
    except Exception:
        app.logger.exception("HOME PAGE DATABASE ERROR")
        return "Website database error. Please try again later.", 500


# =====================================================
# 12. ENQUIRY PAGE
# =====================================================

@app.route("/enquiry")
def enquiry():
    product = request.args.get("product", "")
    return render_template_string(FORM, product=product)


# =====================================================
# 13. SAVE ENQUIRY
# =====================================================

@app.route("/send", methods=["POST"])
def send():
    try:
        name = request.form.get("name", "").strip()
        shop = request.form.get("shop", "").strip()
        phone = request.form.get("phone", "").strip()
        product = request.form.get("product", "").strip()
        quantity = request.form.get("quantity", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not phone:
            flash("Please enter your name and phone number.")
            return redirect(url_for("enquiry"))

        get_db().table("inquiries").insert({
            "name": name,
            "shop": shop,
            "phone": phone,
            "product": product,
            "quantity": quantity,
            "message": message,
            "inquiry_status": "New"
        }).execute()

        return """
        <h2>Thank you!</h2>
        <p>Your enquiry has been submitted successfully.</p>
        <a href="/">Back to Website</a>
        """

    except Exception:
        app.logger.exception("ENQUIRY INSERT FAILED")
        return "Unable to save enquiry. Please try again later.", 500


# =====================================================
# 14. ADMIN LOGIN
# =====================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if not ADMIN_PASSWORD:
        return "ADMIN_PASSWORD is missing from Render settings.", 500

    if request.method == "POST":
        entered = request.form.get("password", "")

        if hmac.compare_digest(entered, ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))

        flash("Incorrect password.")

    return render_template_string(LOGIN_HTML)


# =====================================================
# 15. ADMIN LOGOUT
# =====================================================

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


# =====================================================
# 16. ADMIN DASHBOARD
# =====================================================

@app.route("/admin")
@admin_required
def admin_dashboard():
    try:
        products = get_website_products()
        inquiries = get_database_inquiries()

        return render_template_string(
            ADMIN_HTML,
            products=products,
            inquiries=inquiries
        )

    except Exception:
        app.logger.exception("ADMIN DATABASE ERROR")
        return (
            "Admin database error. Check Render Runtime Logs "
            "for the full traceback.",
            500
        )


# =====================================================
# 17. ADD PRODUCT
# =====================================================

@app.route("/admin/add", methods=["POST"])
@admin_required
def add_product():
    try:
        name = request.form.get("name", "").strip()

        if not name:
            flash("Product name is required.")
            return redirect(url_for("admin_dashboard"))

        get_db().table("products").insert({
            "name": name,
            "category": request.form.get("category", "").strip(),
            "price": request.form.get("price", "").strip(),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip()
        }).execute()

        flash("Product added successfully.")

    except Exception:
        app.logger.exception("PRODUCT INSERT FAILED")
        flash("Could not add product. Check Render Runtime Logs.")

    return redirect(url_for("admin_dashboard"))


# =====================================================
# 18. EDIT PRODUCT
# =====================================================

@app.route("/admin/edit/<int:product_id>", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):
    try:
        db = get_db()

        if request.method == "POST":
            db.table("products").update({
                "name": request.form.get("name", "").strip(),
                "category": request.form.get("category", "").strip(),
                "price": request.form.get("price", "").strip(),
                "description": request.form.get("description", "").strip(),
                "image_url": request.form.get("image_url", "").strip()
            }).eq("id", product_id).execute()

            flash("Product updated successfully.")
            return redirect(url_for("admin_dashboard"))

        result = (
            db.table("products")
            .select("*")
            .eq("id", product_id)
            .limit(1)
            .execute()
        )

        if not result.data:
            return "Product not found.", 404

        return render_template_string(
            EDIT_HTML,
            p=result.data[0]
        )

    except Exception:
        app.logger.exception("PRODUCT UPDATE FAILED")
        return "Could not edit product. Check Render Runtime Logs.", 500


# =====================================================
# 19. DELETE PRODUCT
# =====================================================

@app.route("/admin/delete/<int:product_id>", methods=["POST"])
@admin_required
def delete_product(product_id):
    try:
        get_db().table("products").delete().eq(
            "id", product_id
        ).execute()

        flash("Product deleted successfully.")

    except Exception:
        app.logger.exception("PRODUCT DELETE FAILED")
        flash("Could not delete product. Check Render Runtime Logs.")

    return redirect(url_for("admin_dashboard"))


# =====================================================
# 20. UPDATE ENQUIRY STATUS
# =====================================================

@app.route(
    "/admin/inquiry-status/<int:inquiry_id>",
    methods=["POST"]
)
@admin_required
def update_inquiry_status(inquiry_id):
    try:
        status = request.form.get("inquiry_status", "New")

        if status not in ["New", "Contacted", "Completed"]:
            return "Invalid status.", 400

        get_db().table("inquiries").update({
            "inquiry_status": status
        }).eq("id", inquiry_id).execute()

        flash("Enquiry status updated.")

    except Exception:
        app.logger.exception("INQUIRY STATUS UPDATE FAILED")
        flash("Could not update enquiry status.")

    return redirect(url_for("admin_dashboard"))


# =====================================================
# 21. DELETE ENQUIRY
# =====================================================

@app.route(
    "/admin/inquiry-delete/<int:inquiry_id>",
    methods=["POST"]
)
@admin_required
def delete_inquiry(inquiry_id):
    try:
        get_db().table("inquiries").delete().eq(
            "id", inquiry_id
        ).execute()

        flash("Enquiry deleted.")

    except Exception:
        app.logger.exception("INQUIRY DELETE FAILED")
        flash("Could not delete enquiry.")

    return redirect(url_for("admin_dashboard"))


# =====================================================
# 22. START APP
# =====================================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
