import os
import hmac
import logging
import re
from functools import wraps

from flask import (
    Flask, render_template_string, request,
    redirect, url_for, session
)
from supabase import create_client


# ==================================================
# 1. APP SETTINGS
# ==================================================

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

logging.basicConfig(level=logging.INFO)

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

supabase = None


# ==================================================
# 2. ORIGINAL SIX PRODUCTS
# ==================================================

ORIGINAL_PRODUCTS = [
    {
        "name": "MAS Glass Cleaner",
        "category": "Cleaning Products",
        "emoji": "🧴",
        "image_url": ""
    },
    {
        "name": "MAS Detergent",
        "category": "Laundry Care",
        "emoji": "🫧",
        "image_url": ""
    },
    {
        "name": "MAS Hand Wash",
        "category": "Personal Care",
        "emoji": "🧼",
        "image_url": ""
    },
    {
        "name": "MAS Ayush Immunity Syrup",
        "category": "Ayurvedic Care",
        "emoji": "🌿",
        "image_url": ""
    },
    {
        "name": "MAS Herbal Chyawanprash",
        "category": "Ayurvedic Care",
        "emoji": "🍃",
        "image_url": ""
    },
    {
        "name": "MAS Herbal Pain Relief Oil",
        "category": "Herbal Care",
        "emoji": "🌱",
        "image_url": ""
    }
]


# ==================================================
# 3. SUPABASE DATABASE
# ==================================================

def get_db():
    global supabase

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError(
            "SUPABASE_URL or SUPABASE_KEY is missing."
        )

    if supabase is None:
        supabase = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )

    return supabase


def get_database_products():
    result = (
        get_db()
        .table("products")
        .select("*")
        .order("id")
        .execute()
    )

    return result.data or []


def get_website_products():
    database_products = get_database_products()

    database_by_name = {
        (p.get("name") or "").strip().lower(): p
        for p in database_products
    }

    website_products = []
    original_names = set()

    for original in ORIGINAL_PRODUCTS:
        name = original["name"]
        key = name.lower()
        original_names.add(key)

        saved = database_by_name.get(key)

        if saved:
            product = dict(original)
            product.update(saved)
            product["emoji"] = original["emoji"]
        else:
            product = dict(original)

        website_products.append(product)

    for product in database_products:
        name = (product.get("name") or "").strip()

        if name.lower() not in original_names:
            product = dict(product)
            product["emoji"] = "📦"
            website_products.append(product)

    return website_products


def get_database_inquiries():
    result = (
        get_db()
        .table("inquiries")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    inquiries = result.data or []

    for inquiry in inquiries:
        phone = re.sub(
            r"\D",
            "",
            str(inquiry.get("phone") or "")
        )

        if len(phone) == 10:
            whatsapp_phone = "91" + phone
        elif len(phone) == 12 and phone.startswith("91"):
            whatsapp_phone = phone
        else:
            whatsapp_phone = ""

        inquiry["whatsapp_phone"] = whatsapp_phone

    return inquiries


# ==================================================
# 4. ADMIN LOGIN PROTECTION
# ==================================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin"):
            return redirect(url_for("admin_login"))

        return function(*args, **kwargs)

    return wrapper


# ==================================================
# 5. ORIGINAL WEBSITE DESIGN
# ==================================================

HTML = """
<!doctype html>
<html lang="en">

<head>

<meta name="google-site-verification"
content="is3pG6yRMpg6earNRQIgma-nm3wiiut7ZFlGVCoxyr4" />

<meta charset="utf-8">

<meta name="viewport"
content="width=device-width,initial-scale=1">

<title>SAMRIDDHI ENTERPRISES | Wholesale Supplier</title>

<style>

*{box-sizing:border-box}

body{
    margin:0;
    font-family:Arial,sans-serif;
    background:#f3f7fc;
    color:#102f61
}

.top{
    background:#07377f;
    color:white;
    text-align:center;
    padding:9px;
    font-size:13px
}

header{
    background:white;
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:15px;
    padding:16px 5%;
    box-shadow:0 2px 10px #0001;
    flex-wrap:wrap
}

.brand{
    font-size:clamp(22px,4vw,34px);
    font-weight:900;
    line-height:1.05;
    color:#07377f
}

.brand span{
    color:#ed7b18;
    display:block
}

.tag{
    font-size:12px;
    font-style:italic;
    text-align:right
}

nav a{
    color:#07377f;
    text-decoration:none;
    font-weight:bold;
    margin:0 8px;
    font-size:14px
}

.whatsapp{
    display:inline-block;
    background:#19a83b;
    color:white;
    padding:12px 16px;
    border-radius:24px;
    text-decoration:none;
    font-weight:bold;
    margin:5px
}

.hero img{
    width:100%;
    height:auto;
    display:block
}

section{
    padding:34px 5%;
    text-align:center
}

h2{color:#07377f}

.features,.products{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
    gap:14px
}

.feature,.product{
    background:white;
    padding:18px;
    border-radius:12px;
    box-shadow:0 2px 10px #0001
}

.product .emoji{
    font-size:38px
}

.product img{
    width:100%;
    height:110px;
    object-fit:contain
}

.product h3{
    margin:10px 0 6px
}

.product p{
    font-size:13px;
    color:#53657e
}

.btn{
    display:inline-block;
    background:#07377f;
    color:white;
    padding:11px 16px;
    border-radius:7px;
    text-decoration:none;
    font-weight:bold
}

.about{background:#e8f1ff}

footer{
    background:#07377f;
    color:white;
    text-align:center;
    padding:25px
}

@media(max-width:600px){
    header{justify-content:center;text-align:center}
    nav{width:100%;text-align:center}
    nav a{display:inline-block;margin:7px 5px}
}

</style>

</head>

<body>

<div class="top">
Wholesale Supplier • Laxmanpur Block, Pratapgarh, Uttar Pradesh
</div>

<header>

<div>
    <div class="brand">
        SAMRIDDHI
        <span>ENTERPRISES</span>
    </div>

    <div class="tag">Grow Together...</div>
</div>

<nav>
    <a href="#home">Home</a>
    <a href="#products">Products</a>
    <a href="#about">About</a>
    <a href="#contact">Contact</a>
</nav>

<a class="whatsapp" href="#contact">
    WhatsApp Enquiry
</a>

</header>

<div class="hero" id="home">

<img
src="/static/mas_products.jpg"
alt="MAS products: glass cleaner, detergent, hand wash and herbal care"
>

</div>

<section>

<div class="features">

    <div class="feature">✓ Genuine Products</div>
    <div class="feature">★ Wholesale Pricing</div>
    <div class="feature">➜ Reliable Service</div>
    <div class="feature">🤝 Business Partnership</div>

</div>

</section>

<section id="products">

<h2>Our MAS Products</h2>

<p>Product range shown from our collection</p>

<div class="products">

{% for p in products %}

<div class="product">

    {% if p.image_url %}

        <img src="{{ p.image_url }}" alt="{{ p.name }}">

    {% else %}

        <div class="emoji">{{ p.emoji }}</div>

    {% endif %}

    <h3>{{ p.name }}</h3>

    <p>{{ p.category or "" }}</p>

    <a class="btn"
       href="{{ url_for('enquiry', product=p.name) }}">
       Enquire Now
    </a>

</div>

{% endfor %}

</div>

</section>

<section class="about" id="about">

<h2>About Samriddhi Enterprises</h2>

<p>
Wholesale supplier associated with MAS Marketing Multi Services,
offering cleaning, home care, personal care and herbal products.
</p>

<p>
<b>Address:</b>
Laxmanpur Block, Pratapgarh, Uttar Pradesh, India
</p>

</section>

<section id="contact">

<h2>Wholesale Enquiry</h2>

<p>
Contact either number for product availability and bulk orders.
</p>

<a class="whatsapp"
href="https://wa.me/918127749197?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">

WhatsApp 8127749197

</a>

<a class="whatsapp"
href="https://wa.me/919198866377?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">

WhatsApp 9198866377

</a>

<p>
<a class="btn" href="/enquiry">
Fill Enquiry Form
</a>
</p>

</section>

<footer>

<b>SAMRIDDHI ENTERPRISES</b>

<p>Powered by MAS Marketing Multi Services</p>

<small>© 2026 Samriddhi Enterprises</small>

<br><br>

<a href="/admin/login" style="color:white;font-size:12px;">
Admin Login
</a>

</footer>

</body>
</html>
"""


# ==================================================
# 6. ORIGINAL ENQUIRY FORM
# ==================================================

FORM = """

<!doctype html>
<html>

<head>

<meta name="viewport"
content="width=device-width,initial-scale=1">

<title>Wholesale Enquiry</title>

<style>

body{
    font-family:Arial;
    background:#eef4fc;
    padding:20px;
    color:#123
}

form{
    max-width:480px;
    margin:25px auto;
    background:white;
    padding:22px;
    border-radius:12px
}

input,textarea{
    width:100%;
    padding:12px;
    margin:8px 0 14px;
    border:1px solid #ccd4df;
    border-radius:6px
}

button{
    width:100%;
    padding:13px;
    background:#07377f;
    color:white;
    border:0;
    border-radius:6px;
    font-weight:bold
}

</style>

</head>

<body>

<form method="post" action="/send">

<h2>Wholesale Enquiry</h2>

<input name="name" placeholder="Your name" required>

<input name="shop" placeholder="Shop / business name">

<input name="phone"
type="tel"
placeholder="Mobile number"
required>

<input name="product"
value="{{ product }}"
placeholder="Product interested in">

<input name="quantity" placeholder="Required quantity">

<textarea name="message"
rows="4" placeholder="Message"></textarea>

<button type="submit">Submit Enquiry</button>

<p><a href="/">Back to website</a></p>

</form>

</body>
</html>

"""


# ==================================================
# 7. ADMIN LOGIN PAGE
# ==================================================

LOGIN_HTML = """

<!doctype html>
<html>

<head>

<meta name="viewport"
content="width=device-width,initial-scale=1">

<title>Admin Login</title>

</head>

<body style="font-family:Arial;background:#eef4fc;padding:25px">

<div style="max-width:380px;margin:50px auto;background:white;padding:25px;border-radius:12px">

<h2>Samriddhi Admin Login</h2>

{% if error %}
<p style="color:red">{{ error }}</p>
{% endif %}

<form method="POST">

<input
type="password"
name="password"
placeholder="Admin Password"
required
style="width:95%;padding:12px;margin:12px 0">

<button
type="submit"
style="width:100%;padding:12px;background:#07377f;color:white;border:0">

Login

</button>

</form>

<p><a href="/">Back to Website</a></p>

</div>

</body>
</html>

"""


# ==================================================
# 8. ADMIN DASHBOARD
# ==================================================

ADMIN_HTML = """

<!doctype html>
<html>

<head>

<meta name="viewport"
content="width=device-width,initial-scale=1">

<title>Samriddhi Admin Dashboard</title>

<style>

body{
    font-family:Arial;
    background:#f3f7fc;
    padding:15px;
    color:#123
}

.container{
    max-width:850px;
    margin:auto
}

.panel{
    background:white;
    padding:18px;
    margin-bottom:18px;
    border-radius:12px;
    box-shadow:0 2px 8px #0001;
    overflow-wrap:anywhere
}

input,textarea,select{
    width:100%;
    box-sizing:border-box;
    padding:11px;
    margin:7px 0;
    border:1px solid #ccd4df;
    border-radius:6px
}

button{
    padding:11px 16px;
    background:#07377f;
    color:white;
    border:0;
    border-radius:6px;
    margin-top:8px;
    cursor:pointer
}

.delete{
    background:#c62828
}

.contact{
    display:inline-block;
    background:#19a83b;
    color:white;
    padding:11px 16px;
    border-radius:6px;
    text-decoration:none;
    margin-top:8px
}

</style>

</head>

<body>

<div class="container">

<h1>Samriddhi Admin Dashboard</h1>

<p>
<a href="/" target="_blank">View Website</a>
|
<a href="/admin/logout">Logout</a>
</p>


<!-- ADD PRODUCT -->

<div class="panel">

<h2>Add New Product</h2>

<form action="/admin/add" method="POST">

<input name="name"
placeholder="Product name" required>

<input name="price"
type="number" min="0" step="0.01"
placeholder="Price">

<input name="category"
placeholder="Category">

<textarea name="description"
placeholder="Product description"></textarea>

<input name="image_url"
type="url"
placeholder="Direct product image URL">

<button type="submit">Add Product</button>

</form>

</div>


<!-- PRODUCTS -->

<h2>Products in Database</h2>

{% for p in products %}

<div class="panel">

<h3>{{ p.name }}</h3>

<form action="/admin/edit/{{ p.id }}" method="POST">

<input name="name"
value="{{ p.name }}" required>

<input name="price"
type="number" min="0" step="0.01"
value="{{ p.price or 0 }}">

<input name="category"
value="{{ p.category or '' }}">

<textarea name="description"
placeholder="Product description">{{ p.description or '' }}</textarea>

<input name="image_url"
type="url"
value="{{ p.image_url or '' }}"
placeholder="Direct product image URL">

<button type="submit">Save Changes</button>

</form>

<form action="/admin/delete/{{ p.id }}"
method="POST"
onsubmit="return confirm('Delete this product?')">

<button class="delete" type="submit">
Delete Product
</button>

</form>

</div>

{% else %}

<div class="panel">
<p>No additional products in the database yet.</p>
</div>

{% endfor %}


<!-- CUSTOMER INQUIRIES -->

<h2>Customer Inquiries</h2>

{% for q in inquiries %}

<div class="panel">

<h3>{{ q.name }}</h3>

<p><b>Received:</b> {{ q.created_at }}</p>

<p><b>Shop:</b> {{ q.shop or 'Not provided' }}</p>

<p><b>Phone:</b> {{ q.phone }}</p>

<p><b>Product:</b> {{ q.product or 'Not specified' }}</p>

<p><b>Quantity:</b> {{ q.quantity or 'Not specified' }}</p>

<p><b>Message:</b> {{ q.message or 'No message' }}</p>

<p>
<b>Status:</b> {{ q.inquiry_status or 'New' }}
</p>

{% if q.whatsapp_phone %}

<a class="contact"
href="https://wa.me/{{ q.whatsapp_phone }}"
target="_blank"
rel="noopener">
Contact on WhatsApp
</a>

{% endif %}

<form action="/admin/inquiry-status/{{ q.id }}"
method="POST">

<label>Update inquiry status</label>

<select name="status">

<option value="New"
{% if q.inquiry_status == 'New' %}selected{% endif %}>
New
</option>

<option value="Contacted"
{% if q.inquiry_status == 'Contacted' %}selected{% endif %}>
Contacted
</option>

<option value="Completed"
{% if q.inquiry_status == 'Completed' %}selected{% endif %}>
Completed
</option>

</select>

<button type="submit">Update Status</button>

</form>

<form action="/admin/inquiry-delete/{{ q.id }}"
method="POST"
onsubmit="return confirm('Delete this inquiry?')">

<button class="delete" type="submit">
Delete Inquiry
</button>

</form>

</div>

{% else %}

<div class="panel">
<p>No customer inquiries yet.</p>
</div>

{% endfor %}

</div>

</body>
</html>

"""


# ==================================================
# 9. HOMEPAGE ROUTE
# ==================================================

@app.route("/")
def home():

    try:
        products = get_website_products()

    except Exception:
        app.logger.exception("HOMEPAGE DATABASE ERROR")

        products = [
            dict(p) for p in ORIGINAL_PRODUCTS
        ]

    return render_template_string(
        HTML,
        products=products
    )


# ==================================================
# 10. ENQUIRY ROUTES
# ==================================================

@app.route("/enquiry")
def enquiry():

    return render_template_string(
        FORM,
        product=request.args.get("product", "")
    )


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
            return (
                "Please enter your name and phone number.",
                400
            )

        if len(name) > 150 or len(phone) > 30:
            return "Please check your name and phone number.", 400

        data = {
            "name": name,
            "shop": shop,
            "phone": phone,
            "product": product,
            "quantity": quantity,
            "message": message,
            "inquiry_status": "New"
        }

        get_db().table("inquiries").insert(data).execute()

        app.logger.info(
            "New customer inquiry saved successfully."
        )

        return """
        <!doctype html>
        <html>
        <head>
        <meta name="viewport" content="width=device-width,initial-scale=1">
        <title>Inquiry Submitted</title>
        </head>
        <body style="font-family:Arial;text-align:center;padding:35px;background:#eef4fc">
        <h2>Thank you!</h2>
        <p>Your enquiry was submitted successfully.</p>
        <p>Samriddhi Enterprises will contact you soon.</p>
        <a href="/">Return to website</a>
        </body>
        </html>
        """

    except Exception:
        app.logger.exception("INQUIRY SAVE ERROR")

        return (
            "Could not submit your enquiry. Please try again later.",
            500
        )


# ==================================================
# 11. ADMIN LOGIN
# ==================================================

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

    return render_template_string(
        LOGIN_HTML,
        error=error
    )


@app.route("/admin/logout")
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))


# ==================================================
# 12. ADMIN DASHBOARD
# ==================================================

@app.route("/admin")
@admin_required
def admin():

    try:
        products = get_database_products()
        inquiries = get_database_inquiries()

        return render_template_string(
            ADMIN_HTML,
            products=products,
            inquiries=inquiries
        )

    except Exception:
        app.logger.exception("ADMIN DATABASE ERROR")

        return (
            "Database error. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 13. ADD PRODUCT
# ==================================================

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

        return (
            "Could not add product. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 14. EDIT PRODUCT
# ==================================================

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

        return (
            "Could not update product. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 15. DELETE PRODUCT
# ==================================================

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

        return (
            "Could not delete product. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 16. UPDATE INQUIRY STATUS
# ==================================================

@app.route(
    "/admin/inquiry-status/<int:inquiry_id>",
    methods=["POST"]
)
@admin_required
def inquiry_status(inquiry_id):

    try:
        status = request.form.get("status", "New")

        if status not in ["New", "Contacted", "Completed"]:
            return "Invalid inquiry status.", 400

        get_db().table("inquiries").update({
            "inquiry_status": status
        }).eq(
            "id", inquiry_id
        ).execute()

        return redirect(url_for("admin"))

    except Exception:
        app.logger.exception("INQUIRY STATUS ERROR")

        return (
            "Could not update inquiry. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 17. DELETE INQUIRY
# ==================================================

@app.route(
    "/admin/inquiry-delete/<int:inquiry_id>",
    methods=["POST"]
)
@admin_required
def inquiry_delete(inquiry_id):

    try:
        get_db().table("inquiries").delete().eq(
            "id", inquiry_id
        ).execute()

        return redirect(url_for("admin"))

    except Exception:
        app.logger.exception("INQUIRY DELETE ERROR")

        return (
            "Could not delete inquiry. Check Render Runtime Logs.",
            500
        )


# ==================================================
# 18. START APPLICATION
# ==================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
