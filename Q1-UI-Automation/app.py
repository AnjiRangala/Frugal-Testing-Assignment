"""Local synthetic e-commerce app for UI automation and fault-injection tests."""

from __future__ import annotations

import os
import threading
from copy import deepcopy
from typing import Any

from flask import Flask, jsonify, render_template, request

PRODUCTS: list[dict[str, Any]] = [
    {"id": "trail-runner", "name": "Trail Runner", "category": "Footwear", "price": 84.50, "sizes": ["S", "M", "L"]},
    {"id": "field-jacket", "name": "Field Jacket", "category": "Outerwear", "price": 129.00, "sizes": ["S", "M", "L"]},
    {"id": "studio-pack", "name": "Studio Pack", "category": "Accessories", "price": 48.00, "sizes": ["S", "M", "L"]},
]


def create_app() -> Flask:
    application = Flask(__name__)
    application.config["JSON_SORT_KEYS"] = True
    state_lock = threading.RLock()
    cart: list[dict[str, Any]] = []
    products_by_id = {product["id"]: product for product in PRODUCTS}

    def cart_snapshot() -> dict[str, Any]:
        items = deepcopy(cart)
        return {"items": items, "total": round(sum(item["unit_price"] * item["quantity"] for item in items), 2)}

    @application.get("/")
    def product_page():
        return render_template("index.html")

    @application.get("/cart")
    def cart_page():
        return render_template("cart.html")

    @application.get("/api/products")
    def list_products():
        return jsonify({"products": deepcopy(PRODUCTS)})

    @application.post("/api/cart")
    def add_to_cart():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "JSON object required"}), 400
        product = products_by_id.get(data.get("product_id"))
        size = data.get("size")
        if product is None or size not in product["sizes"]:
            return jsonify({"error": "Unknown product or size"}), 400

        with state_lock:
            item = next((entry for entry in cart if entry["product_id"] == product["id"] and entry["size"] == size), None)
            if item is None:
                cart.append(
                    {
                        "product_id": product["id"],
                        "name": product["name"],
                        "size": size,
                        "quantity": 1,
                        "unit_price": product["price"],
                    }
                )
            else:
                item["quantity"] += 1
            return jsonify(cart_snapshot()), 201

    @application.get("/api/cart")
    def get_cart():
        with state_lock:
            return jsonify(cart_snapshot())

    @application.put("/api/cart/quantity")
    def update_cart_quantity():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "JSON object required"}), 400
        quantity = data.get("quantity")
        if type(quantity) is not int or quantity < 1:
            return jsonify({"error": "Quantity must be a positive integer"}), 400

        with state_lock:
            item = next(
                (
                    entry
                    for entry in cart
                    if entry["product_id"] == data.get("product_id") and entry["size"] == data.get("size")
                ),
                None,
            )
            if item is None:
                return jsonify({"error": "Cart item not found"}), 404
            item["quantity"] = quantity
            return jsonify(cart_snapshot())

    return application


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("UI_AUTOMATION_PORT", "5001")), threaded=True, debug=False)