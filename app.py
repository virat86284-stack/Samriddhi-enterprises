from flask import Flask, render_template_string, request

app = Flask(__name__)

PRODUCTS = [
    ("MAS Glass Cleaner", "Cleaning Products", "🧴"),
    ("MAS Detergent", "Laundry Care", "🫧"),
    ("MAS Hand Wash", "Personal Care", "🧼"),
    ("MAS Ayush Immunity Syrup", "Ayurvedic Care", "🌿"),
    ("MAS Herbal Chyawanprash", "Ayurvedic Care", "🍃"),
    ("MAS Herbal Pain Relief Oil", "Herbal Care", "🌱"),
]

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
.product .emoji{font-size:38px}.product h3{margin:10px 0 6px}.product p{font-size:13px;color:#53657e}
.btn{display:inline-block;background:#07377f;color:white;padding:11px 16px;border-radius:7px;text-decoration:none;font-weight:bold}
.about{background:#e8f1ff}footer{background:#07377f;color:white;text-align:center;padding:25px}
</style></head><body>
<div class="top">Wholesale Supplier • Laxmanpur Block, Pratapgarh, Uttar Pradesh</div>
<header><div><div class="brand">SAMRIDDHI <span>ENTERPRISES</span></div><div class="tag">Grow Together...</div></div>
<nav><a href="#home">Home</a><a href="#products">Products</a><a href="#about">About</a><a href="#contact">Contact</a></nav>
<a class="whatsapp" href="#contact">WhatsApp Enquiry</a></header>
<div class="hero" id="home"><img src="/static/mas_products.jpg" alt="MAS products: glass cleaner, detergent, hand wash and herbal care"></div>
<section><div class="features"><div class="feature">✓ Genuine Products</div><div class="feature">★ Wholesale Pricing</div><div class="feature">➜ Reliable Service</div><div class="feature">🤝 Business Partnership</div></div></section>
<section id="products"><h2>Our MAS Products</h2><p>Product range shown from our collection</p><div class="products">
{% for name, category, emoji in products %}
<div class="product"><div class="emoji">{{emoji}}</div><h3>{{name}}</h3><p>{{category}}</p><a class="btn" href="/enquiry?product={{name|urlencode}}">Enquire Now</a></div>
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
@app.route("/")
def home():
    return render_template_string(HTML, products=PRODUCTS)
@app.route("/enquiry")
def enquiry():
    return render_template_string(FORM, product=request.args.get("product",""))
@app.route("/send", methods=["POST"])
def send():
    return "<h2>Thank you! Your enquiry was submitted.</h2><p><a href='/'>Return to website</a></p><p>For a direct reply, use either WhatsApp number on the Contact section.</p>"
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
