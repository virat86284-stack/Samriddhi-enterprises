import os
import hmac
from functools import wraps
from flask import (
    Flask, render_template_string, request,
    redirect, url_for, session
)
from supabase import create_client

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "temporary-change-this")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

supabase = None

def get_db():
    global supabase
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise RuntimeError("Supabase settings are missing.")
    if supabase is None:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    return supabase

PRODUCTS = [
    ("MAS Glass Cleaner", "Cleaning Products", "🧴"),
    ("MAS Detergent", "Laundry Care", "🫧"),
    ("MAS Hand Wash", "Personal Care", "🧼"),
    ("MAS Ayush Immunity Syrup", "Ayurvedic Care", "🌿"),
    ("MAS Herbal Chyawanprash", "Ayurvedic Care", "🍃"),
    ("MAS Herbal Pain Relief Oil", "Herbal Care", "🌱"),
]

def get_products():
    db = get_db()
    result = db.table("products").select("*").order("id").execute()
    if not result.data:
        initial = [
            {
                "name": n, "category": c,
                "description": c, "price": 0,
                "image_url": ""
            }
            for n, c, e in PRODUCTS
        ]
        db.table("products").insert(initial).execute()
        result = db.table("products").select("*").order("id").execute()
    return result.data or []

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

HTML = """
<!doctype html><html lang="en"><head>
<meta name="google-site-verification" content="is3pG6yRMpg6earNRQIgma-nm3wiiut7ZFlGVCoxyr4" />
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SAMRIDDHI ENTERPRISES | Wholesale Supplier</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#f3f7fc;color:#102f61}
.top{background:#07377f;color:white;text-align:center;padding:9px;font-size:13px}
header{background:white;display:flex;align-items:center;justify-content:space-between;gap:15px;padding:16px 5%;box-shadow:0 2px 10px #0001;flex-wrap:wrap}
.brand{font-size:clamp(22px,4vw,34px);font-weight:900;line-height:1.05;color:#07377f}.brand span{color:#ed7b18;display:block}
.tag{font-size:12px;font-style:italic;text-align:right}nav a{color:#07377f;text-decoration:none;font-weight:bold;margin:0 8px;font-size:14px}
.whatsapp{display:inline-block;background:#19a83b;color:white;padding:12px 16px;border-radius:24px;text-decoration:none;font-weight:bold;margin:5px}
.hero img{width:100%;height:auto;display:block}
section{padding:34px 5%;text-align:center}h2{color:#07377f}
.features,.products{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.feature,.product{background:white;padding:18px;border-radius:12px;box-shadow:0 2px 10px #0001}
.product img{width:100%;height:145px;object-fit:contain}.product .emoji{font-size:38px}.product h3{margin:10px 0 6px}.product p{font-size:13px;color:#53657e}
.btn{display:inline-block;background:#07377f;color:white;padding:11px 16px;border-radius:7px;text-decoration:none;font-weight:bold}
.about{background:#e8f1ff}footer{background:#07377f;color:white;text-align:center;padding:25px}
</style></head><body>
<div class="top">Wholesale Supplier • Laxmanpur Block, Pratapgarh, Uttar Pradesh</div>
<header><div><div class="brand">SAMRIDDHI <span>ENTERPRISES</span></div><div class="tag">Grow Together...</div></div>
<nav><a href="#home">Home</a><a href="#products">Products</a><a href="#about">About</a><a href="#contact">Contact</a></nav>
<a class="whatsapp" href="#contact">WhatsApp Enquiry</a></header>
<div class="hero" id="home"><img src="/static/mas_products.jpg" alt="MAS products"></div>
<section><div class="features"><div class="feature">✓ Genuine Products</div><div class="feature">★ Wholesale Pricing</div><div class="feature">➜ Reliable Service</div><div class="feature">🤝 Business Partnership</div></div></section>
<section id="products"><h2>Our MAS Products</h2><p>Product range shown from our collection</p><div class="products">
{% for p in products %}
<div class="product">
{% if p.image_url %}<img src="{{p.image_url}}" alt="{{p.name}}">
{% else %}<div class="emoji">📦</div>{% endif %}
<h3>{{p.name}}</h3><p>{{p.category or ''}}</p>
{% if p.price and p.price|float > 0 %}<p>Price: ₹{{p.price}}</p>{% endif %}
<a class="btn" href="/enquiry?product={{p.name|urlencode}}">Enquire Now</a>
</div>
{% endfor %}</div></section>
<section class="about" id="about"><h2>About Samriddhi Enterprises</h2>
<p>Wholesale supplier associated with MAS Marketing Multi Services, offering cleaning, home care, personal care and herbal products.</p>
<p><b>Address:</b> Laxmanpur Block, Pratapgarh, Uttar Pradesh, India</p></section>
<section id="contact"><h2>Wholesale Enquiry</h2><p>Contact either number for product availability and bulk orders.</p>
<a class="whatsapp" href="https://wa.me/918127749197?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">WhatsApp 8127749197</a>
<a class="whatsapp" href="https://wa.me/919198866377?text=Hello%20Samriddhi%20Enterprises%2C%20I%20want%20a%20wholesale%20enquiry.">WhatsApp 9198866377</a>
<p><a class="btn" href="/enquiry">Fill Enquiry Form</a></p></section>
<footer><b>SAMRIDDHI ENTERPRISES</b><p>Powered by MAS Marketing Multi Services</p><small>© 2026 Samriddhi Enterprises</small></footer>
</body></html>
"""

FORM = """<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>Wholesale Enquiry</title>
<style>body{font-family:Arial;background:#eef4fc;padding:20px;color:#123}form{max-width:480px;margin:25px auto;background:white;padding:22px;border-radius:12px}
input,textarea{width:100%;padding:12px;margin:8px 0 14px;border:1px solid #ccd4df;border-radius:6px}button{width:100%;padding:13px;background:#07377f;color:white;border:0;border-radius:6px;font-weight:bold}</style></head>
<body><form method="post" action="/send"><h2>Wholesale Enquiry</h2>
<input name="name" placeholder="Your name" required><input name="shop" placeholder="Shop / business name">
<input name="phone" placeholder="Mobile number" required><input name="product" value="{{product}}" placeholder="Product interested in">
<input name="quantity" placeholder="Required quantity"><textarea name="message" rows="4" placeholder="Message"></textarea>
<button type="submit">Submit Enquiry</button><p><a href="/">Back to website</a></p></form></body></html>"""

LOGIN_HTML = """
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Admin Login</title><style>
body{font-family:Arial;background:#eef4fc;padding:20px}
form{max-width:400px;margin:50px auto;background:white;padding:25px;border-radius:12px}
input,button{width:100%;padding:13px;margin:10px 0;border-radius:6px;border:1px solid #ccc}
button{background:#07377f;color:white;border:0}
</style></head><body><form method="post">
<h2>Samriddhi Admin Login</h2>
<input type="password" name="password" placeholder="Admin password" required>
<button type="submit">Login</button>
<p>{{error}}</p><a href="/">Back to website</a>
</form></body></html>
"""

ADMIN_HTML = """
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Product Admin</title><style>
body{font-family:Arial;background:#eef4fc;padding:15px;color:#123}
.wrap{max-width:700px;margin:auto}
.card{background:white;padding:18px;margin:14px 0;border-radius:10px}
input,textarea,button{width:100%;padding:12px;margin:7px 0;border:1px solid #ccd4df;border-radius:6px}
button{background:#07377f;color:white;border:0;font-weight:bold}
.delete{background:#b42318}
a{color:#07377f}
</style></head><body><div class="wrap">
<h2>Samriddhi Enterprises – Admin Panel</h2>
<p><a href="/">View website</a> | <a href="/admin/logout">Logout</a></p>
{% if error %}<p style="color:red">{{error}}</p>{% endif %}
<div class="card"><h3>Add New Product</h3>
<form method="post" action="/admin/add">
<input name="name" placeholder="Product name" required>
<input name="price" type="number" step="0.01" min="0" placeholder="Price">
<input name="category" placeholder="Category">
<textarea name="description" placeholder="Description"></textarea>
<input name="image_url" type="url" placeholder="Product image URL (optional)">
<button type="submit">Add Product</button></form></div>
<h3>Existing Products</h3>
{% for p in products %}
<div class="card"><b>{{p.name}}</b> — {{p.category or ''}}<br>
{% if p.image_url %}<img src="{{p.image_url}}" style="max-width:100px;max-height:100px">{% endif %}
<form method="post" action="/admin/edit/{{p.id}}">
<input name="name" value="{{p.name}}" required>
<input name="price" type="number" step="0.01" min="0" value="{{p.price or 0}}">
<input name="category" value="{{p.category or ''}}" placeholder="Category">
<textarea name="description" placeholder="Description">{{p.description or ''}}</textarea>
<input name="image_url" type="url" value="{{p.image_url or ''}}" placeholder="Image URL">
<button type="submit">Save Changes</button></form>
<form method="post" action="/admin/delete/{{p.id}}" onsubmit="return confirm('Delete this product?')">
<button class="delete" type="submit">Delete Product</button></form>
</div>{% endfor %}
</div></body></html>
"""

@app.route("/")
def home():
    try:
        products = get_products()
    except Exception:
        products = [
            {"name": n, "category": c, "image_url": "", "price": 0}
            for n, c, e in PRODUCTS
        ]
    return render_template_string(HTML, products=products)

@app.route("/enquiry")
def enquiry():
    return render_template_string(FORM, product=request.args.get("product", ""))

@app.route("/send", methods=["POST"])
def send():
    return "<h2>Thank you! Your enquiry was submitted.</h2><p><a href='/'>Return to website</a></p><p>For a direct reply, use either WhatsApp number on the Contact section.</p>"

@app.route("/admin", methods=["GET"])
@admin_required
def admin():
    try:
        products = get_db().table("products").select("*").order("id").execute().data or []
        return render_template_string(ADMIN_HTML, products=products, error="")
    except Exception:
        return "Database connection error. Check your Supabase settings.", 500

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = ""
    if request.method == "POST":
        if not ADMIN_PASSWORD:
            error = "Admin password is not configured."
        elif hmac.compare_digest(request.form.get("password", ""), ADMIN_PASSWORD):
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

@app.route("/admin/add", methods=["POST"])
@admin_required
def admin_add():
    try:
        price = float(request.form.get("price") or 0)
        if price < 0:
            raise ValueError("Price cannot be negative.")
        data = {
            "name": request.form["name"].strip(),
            "price": price,
            "category": request.form.get("category", "").strip(),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip()
        }
        if not data["name"]:
            raise ValueError("Product name is required.")
        get_db().table("products").insert(data).execute()
        return redirect(url_for("admin"))
    except Exception as e:
        return f"Could not add product: {e}", 400

@app.route("/admin/edit/<int:product_id>", methods=["POST"])
@admin_required
def admin_edit(product_id):
    try:
        price = float(request.form.get("price") or 0)
        if price < 0:
            raise ValueError("Price cannot be negative.")
        data = {
            "name": request.form["name"].strip(),
            "price": price,
            "category": request.form.get("category", "").strip(),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip()
        }
        get_db().table("products").update(data).eq("id", product_id).execute()
        return redirect(url_for("admin"))
    except Exception as e:
        return f"Could not update product: {e}", 400

@app.route("/admin/delete/<int:product_id>", methods=["POST"])
@admin_required
def admin_delete(product_id):
    try:
        get_db().table("products").delete().eq("id", product_id).execute()
        return redirect(url_for("admin"))
    except Exception as e:
        return f"Could not delete product: {e}", 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
