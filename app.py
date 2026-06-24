from datetime import datetime
from pathlib import Path
import json
import uuid

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "change-this-secret"
data_file = Path(__file__).parent / "data.json"


def load_data():
    if data_file.exists():
        with open(data_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"customers": [], "products": [], "documents": []}


def save_data(data):
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def next_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def build_items_from_form(form):
    items = []
    for index in range(1, 6):
        name = form.get(f"item_name_{index}", "").strip()
        qty = form.get(f"item_qty_{index}", "").strip()
        price = form.get(f"item_price_{index}", "").strip()
        if not name:
            continue
        try:
            qty_val = float(qty)
            price_val = float(price)
        except ValueError:
            return None, f"Item {index} quantity and price must be numeric."
        items.append({
            "name": name,
            "quantity": qty_val,
            "unit_price": price_val,
            "subtotal": round(qty_val * price_val, 2),
        })
    return items, None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/customers")
def customers():
    data = load_data()
    return render_template("customers.html", customers=data["customers"])


@app.route("/customers/add", methods=["GET", "POST"])
def add_customer():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        if not name:
            flash("Customer name is required.", "danger")
            return redirect(url_for("add_customer"))
        data = load_data()
        customer = {
            "id": next_id("CUST"),
            "name": name,
            "phone": phone,
            "address": address,
            "created_at": datetime.now().isoformat(),
        }
        data["customers"].append(customer)
        save_data(data)
        flash("Customer added successfully.", "success")
        return redirect(url_for("customers"))
    return render_template("customer_form.html")


@app.route("/products")
def products():
    data = load_data()
    return render_template("products.html", products=data["products"])


@app.route("/products/add", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        sku = request.form.get("sku", "").strip() or next_id("SKU")
        price = request.form.get("price", "").strip()
        stock = request.form.get("stock", "").strip() or "0"
        category = request.form.get("category", "").strip()
        if not name or not price:
            flash("Product name and price are required.", "danger")
            return redirect(url_for("add_product"))
        try:
            price_val = float(price)
            stock_val = float(stock)
        except ValueError:
            flash("Price and stock must be numeric.", "danger")
            return redirect(url_for("add_product"))
        data = load_data()
        product = {
            "id": next_id("PROD"),
            "name": name,
            "sku": sku,
            "price": price_val,
            "stock": stock_val,
            "category": category,
            "created_at": datetime.now().isoformat(),
        }
        data["products"].append(product)
        save_data(data)
        flash("Product added successfully.", "success")
        return redirect(url_for("products"))
    return render_template("product_form.html")


@app.route("/documents")
def documents():
    data = load_data()
    return render_template("documents.html", documents=data["documents"])


@app.route("/documents/create", methods=["GET", "POST"])
def create_document():
    data = load_data()
    if not data["customers"]:
        flash("Add a customer before creating documents.", "warning")
        return redirect(url_for("customers"))
    if request.method == "POST":
        customer_id = request.form.get("customer_id", "").strip()
        doc_type = request.form.get("type", "quote").strip()
        notes = request.form.get("notes", "").strip()
        customer = next((c for c in data["customers"] if c["id"] == customer_id), None)
        if not customer:
            flash("Selected customer is invalid.", "danger")
            return redirect(url_for("create_document"))
        items, error = build_items_from_form(request.form)
        if error:
            flash(error, "danger")
            return redirect(url_for("create_document"))
        if not items:
            flash("At least one line item is required.", "danger")
            return redirect(url_for("create_document"))
        total = round(sum(item["subtotal"] for item in items), 2)
        document = {
            "id": next_id("DOC"),
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "type": doc_type,
            "notes": notes,
            "items": items,
            "total": total,
            "created_at": datetime.now().isoformat(),
        }
        data["documents"].append(document)
        save_data(data)
        flash(f"{doc_type.title()} created successfully.", "success")
        return redirect(url_for("documents"))
    return render_template("document_form.html", customers=data["customers"])


@app.route("/documents/<doc_id>")
def view_document(doc_id):
    data = load_data()
    document = next((d for d in data["documents"] if d["id"] == doc_id), None)
    if not document:
        flash("Document not found.", "danger")
        return redirect(url_for("documents"))
    return render_template("view_document.html", document=document)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
