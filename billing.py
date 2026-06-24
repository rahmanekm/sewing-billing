#!/usr/bin/env python3
import json
import os
import sys
import uuid
from datetime import datetime
from pathlib import Path

data_file = Path(__file__).parent / "data.json"


def load_data():
    if data_file.exists():
        with open(data_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"customers": [], "products": [], "documents": [], "invoices": []}


def save_data(data):
    with open(data_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def next_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def prompt(text, required=True):
    while True:
        value = input(text).strip()
        if value or not required:
            return value


def add_customer(data):
    print("\nAdd a new customer")
    name = prompt("Customer name: ")
    phone = prompt("Phone number: ", required=False)
    address = prompt("Address: ", required=False)
    customer = {
        "id": next_id("CUST"),
        "name": name,
        "phone": phone,
        "address": address,
        "created_at": datetime.now().isoformat(),
    }
    data["customers"].append(customer)
    save_data(data)
    print(f"Customer saved with ID {customer['id']}")


def list_customers(data):
    if not data["customers"]:
        print("No customers found.")
        return
    print("\nCustomers:")
    for cust in data["customers"]:
        print(f"- {cust['id']}: {cust['name']} ({cust.get('phone','-')})")


def find_customer(data, customer_id):
    for cust in data["customers"]:
        if cust["id"] == customer_id:
            return cust
    return None


def search_customer(data):
    query = prompt("Search by name or ID: ")
    found = [c for c in data["customers"] if query.lower() in c["name"].lower() or query.lower() in c["id"].lower()]
    if not found:
        print("No customer matched.")
        return
    print("\nMatching customers:")
    for cust in found:
        print(f"- {cust['id']}: {cust['name']} {cust.get('phone','')} {cust.get('address','')}")


def read_items(data):
    items = []
    print("\nEnter products or service items. Leave item name blank to finish.")
    while True:
        if data["products"]:
            print("\nSaved products:")
            for index, prod in enumerate(data["products"], start=1):
                print(f" {index}. {prod['name']} ({prod['sku']}) @ {prod['price']} stock {prod.get('stock', 0)}")
            selection = prompt("Choose product number, or press Enter for manual item, or blank to finish: ", required=False)
            if selection == "":
                name = prompt(" Item name: ", required=False)
                if not name:
                    break
                qty_text = prompt(" Quantity: ")
                price_text = prompt(" Unit price: ")
                try:
                    qty = float(qty_text)
                    price = float(price_text)
                except ValueError:
                    print("Please enter numeric values for quantity and price.")
                    continue
                items.append({
                    "name": name,
                    "quantity": qty,
                    "unit_price": price,
                    "subtotal": round(qty * price, 2),
                })
                continue
            try:
                index = int(selection) - 1
                if index < 0 or index >= len(data["products"]):
                    raise ValueError
            except ValueError:
                print("Invalid product selection.")
                continue
            product = data["products"][index]
            qty_text = prompt(" Quantity: ")
            try:
                qty = float(qty_text)
            except ValueError:
                print("Please enter a numeric quantity.")
                continue
            items.append({
                "name": product["name"],
                "sku": product["sku"],
                "quantity": qty,
                "unit_price": product["price"],
                "subtotal": round(qty * product["price"], 2),
            })
            continue
        name = prompt(" Item name: ", required=False)
        if not name:
            break
        qty_text = prompt(" Quantity: ")
        price_text = prompt(" Unit price: ")
        try:
            qty = float(qty_text)
            price = float(price_text)
        except ValueError:
            print("Please enter numeric values for quantity and price.")
            continue
        items.append({
            "name": name,
            "quantity": qty,
            "unit_price": price,
            "subtotal": round(qty * price, 2),
        })
    return items


def add_product(data):
    print("\nAdd a new product or service item")
    name = prompt("Product name: ")
    sku = prompt("SKU/code (leave blank to auto-generate): ", required=False) or next_id("SKU")
    price_text = prompt("Unit price: ")
    stock_text = prompt("Stock quantity (optional): ", required=False)
    category = prompt("Category (sales/service): ", required=False)
    try:
        price = float(price_text)
    except ValueError:
        print("Please enter a numeric price.")
        return
    stock = 0
    if stock_text:
        try:
            stock = float(stock_text)
        except ValueError:
            print("Stock quantity must be numeric. Defaulting to 0.")
    product = {
        "id": next_id("PROD"),
        "name": name,
        "sku": sku,
        "price": price,
        "stock": stock,
        "category": category,
        "created_at": datetime.now().isoformat(),
    }
    data["products"].append(product)
    save_data(data)
    print(f"Product saved with ID {product['id']}")


def list_products(data):
    if not data["products"]:
        print("No products found.")
        return
    print("\nProducts:")
    for prod in data["products"]:
        print(f"- {prod['id']}: {prod['name']} ({prod['sku']}) @ {prod['price']} stock {prod.get('stock', 0)}")


def search_product(data):
    query = prompt("Search product by name, SKU, or ID: ")
    found = [p for p in data["products"] if query.lower() in p["name"].lower() or query.lower() in p["sku"].lower() or query.lower() in p["id"].lower()]
    if not found:
        print("No product matched.")
        return
    print("\nMatching products:")
    for prod in found:
        print(f"- {prod['id']}: {prod['name']} ({prod['sku']}) @ {prod['price']} stock {prod.get('stock', 0)}")


def document_type_label(doc_type):
    return {
        "quote": "Quotation",
        "estimate": "Estimate",
        "invoice": "Invoice",
        "repair": "Repair Receipt",
    }.get(doc_type, doc_type.title())


def create_document(data):
    if not data["customers"]:
        print("No customers exist. Add a customer first.")
        return
    list_customers(data)
    customer_id = prompt("Enter customer ID: ")
    customer = find_customer(data, customer_id)
    if not customer:
        print("Customer not found.")
        return
    print(f"Creating document for {customer['name']}")
    doc_types = {
        "1": "quote",
        "2": "estimate",
        "3": "invoice",
        "4": "repair",
    }
    print("Document types:")
    for key, value in doc_types.items():
        print(f" {key}. {document_type_label(value)}")
    type_choice = prompt("Select type: ")
    doc_type = doc_types.get(type_choice)
    if not doc_type:
        print("Invalid type selection.")
        return
    notes = prompt("Notes / repair details: ", required=False)
    items = read_items(data)
    if not items:
        print("Document must have at least one item.")
        return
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
    print(f"{document_type_label(doc_type)} {document['id']} created. Total: {document['total']}")


def list_documents(data):
    if not data["documents"]:
        print("No documents found.")
        return
    print("\nDocuments:")
    for doc in data["documents"]:
        print(f"- {doc['id']}: {document_type_label(doc['type'])} for {doc['customer_name']} total {doc['total']} created {doc['created_at']}")


def view_document(data):
    document_id = prompt("Document ID: ")
    document = next((d for d in data["documents"] if d["id"] == document_id), None)
    if not document:
        print("Document not found.")
        return
    print(f"\n{document_type_label(document['type'])} {document['id']}")
    print(f"Customer: {document['customer_name']}")
    print(f"Created: {document['created_at']}")
    if document.get("notes"):
        print(f"Notes: {document['notes']}")
    print("Items:")
    for item in document["items"]:
        line = f"  - {item['name']}"
        if item.get('sku'):
            line += f" ({item['sku']})"
        line += f" x{item['quantity']} @ {item['unit_price']} = {item['subtotal']}"
        print(line)
    print(f"Total: {document['total']}")


def list_invoices(data):
    if not data["invoices"]:
        print("No invoices found.")
        return
    print("\nInvoices:")
    for inv in data["invoices"]:
        print(f"- {inv['id']}: {inv['customer_name']} total {inv['total']} created {inv['created_at']}")


def view_invoice(data):
    invoice_id = prompt("Invoice ID: ")
    invoice = next((i for i in data["invoices"] if i["id"] == invoice_id), None)
    if not invoice:
        print("Invoice not found.")
        return
    print(f"\nInvoice {invoice['id']}")
    print(f"Customer: {invoice['customer_name']}")
    print(f"Type: {invoice['type']}")
    print(f"Created: {invoice['created_at']}")
    print("Items:")
    for item in invoice["items"]:
        print(f"  - {item['name']} x{item['quantity']} @ {item['unit_price']} = {item['subtotal']}")
    print(f"Total: {invoice['total']}")


def main():
    data = load_data()
    actions = {
        "1": ("Add customer", add_customer),
        "2": ("List customers", list_customers),
        "3": ("Search customer", search_customer),
        "4": ("Add product/service", add_product),
        "5": ("List products", list_products),
        "6": ("Search products", search_product),
        "7": ("Create quotation/estimate/invoice/repair receipt", create_document),
        "8": ("List documents", list_documents),
        "9": ("View document", view_document),
        "10": ("Create invoice (legacy)", create_invoice),
        "11": ("List invoices (legacy)", list_invoices),
        "12": ("View invoice (legacy)", view_invoice),
        "13": ("Exit", None),
    }
    while True:
        print("\n=== Sewing Machine Sales & Service Billing ===")
        for key, (label, _) in actions.items():
            print(f" {key}. {label}")
        choice = prompt("Choose an option: ")
        if choice == "13":
            print("Goodbye.")
            break
        action = actions.get(choice)
        if not action:
            print("Invalid option, try again.")
            continue
        action[1](data)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting.")
        sys.exit(0)
