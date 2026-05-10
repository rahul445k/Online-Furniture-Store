"""
API Client - wraps all FastAPI calls for the Tkinter GUI
"""
import requests
import json
from typing import Optional, Dict, Any

BASE_URL = "http://127.0.0.1:8000"


def _get(endpoint: str, params: dict = None):
    try:
        r = requests.get(f"{BASE_URL}{endpoint}", params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to server. Make sure the backend is running.")
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except:
            detail = str(e)
        raise Exception(detail)


def _post(endpoint: str, data: dict):
    try:
        r = requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to server. Make sure the backend is running.")
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except:
            detail = str(e)
        raise Exception(detail)


def _put(endpoint: str, data: dict = None, params: dict = None):
    try:
        r = requests.put(f"{BASE_URL}{endpoint}", json=data, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to server.")
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except:
            detail = str(e)
        raise Exception(detail)


def _delete(endpoint: str):
    try:
        r = requests.delete(f"{BASE_URL}{endpoint}", timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to server.")
    except requests.exceptions.HTTPError as e:
        try:
            detail = e.response.json().get("detail", str(e))
        except:
            detail = str(e)
        raise Exception(detail)


# ── Auth ──────────────────────────────────────────────────────────────────────
def login(username: str, password: str):
    return _post("/auth/login", {"username": username, "password": password})

def register(username, email, password, full_name=None, phone=None, address=None):
    return _post("/auth/register", {
        "username": username, "email": email, "password": password,
        "full_name": full_name, "phone": phone, "address": address
    })


# ── Products ──────────────────────────────────────────────────────────────────
def get_products(category_id=None, search=None, min_price=None, max_price=None, in_stock=None):
    params = {}
    if category_id: params["category_id"] = category_id
    if search: params["search"] = search
    if min_price is not None: params["min_price"] = min_price
    if max_price is not None: params["max_price"] = max_price
    if in_stock: params["in_stock"] = in_stock
    return _get("/products", params)

def get_product(product_id: int):
    return _get(f"/products/{product_id}")

def create_product(data: dict):
    return _post("/products", data)

def update_product(product_id: int, data: dict):
    return _put(f"/products/{product_id}", data)

def delete_product(product_id: int):
    return _delete(f"/products/{product_id}")


# ── Categories ────────────────────────────────────────────────────────────────
def get_categories():
    return _get("/categories")

def create_category(name: str, description: str = None):
    return _post("/categories", {"name": name, "description": description})

def delete_category(cat_id: int):
    return _delete(f"/categories/{cat_id}")


# ── Cart ──────────────────────────────────────────────────────────────────────
def get_cart(user_id: int):
    return _get(f"/cart/{user_id}")

def add_to_cart(user_id: int, product_id: int, quantity: int = 1):
    return _post("/cart", {"user_id": user_id, "product_id": product_id, "quantity": quantity})

def update_cart_item(cart_id: int, quantity: int):
    return _put(f"/cart/{cart_id}", params={"quantity": quantity})

def remove_from_cart(cart_id: int):
    return _delete(f"/cart/{cart_id}")

def clear_cart(user_id: int):
    return _delete(f"/cart/user/{user_id}")


# ── Orders ────────────────────────────────────────────────────────────────────
def get_all_orders():
    return _get("/orders")

def get_user_orders(user_id: int):
    return _get(f"/orders/user/{user_id}")

def get_order(order_id: int):
    return _get(f"/orders/{order_id}")

def create_order(user_id: int, shipping_address: str, notes: str = None):
    return _post("/orders", {"user_id": user_id, "shipping_address": shipping_address, "notes": notes})

def update_order_status(order_id: int, status: str):
    return _put(f"/orders/{order_id}/status", {"status": status})


# ── Reviews ───────────────────────────────────────────────────────────────────
def get_reviews(product_id: int):
    return _get(f"/reviews/product/{product_id}")

def add_review(product_id: int, user_id: int, rating: int, comment: str = None):
    return _post("/reviews", {"product_id": product_id, "user_id": user_id, "rating": rating, "comment": comment})


# ── Wishlist ──────────────────────────────────────────────────────────────────
def get_wishlist(user_id: int):
    return _get(f"/wishlist/{user_id}")

def add_to_wishlist(user_id: int, product_id: int):
    return _post("/wishlist", {"user_id": user_id, "product_id": product_id})

def remove_from_wishlist(wishlist_id: int):
    return _delete(f"/wishlist/{wishlist_id}")


# ── Dashboard ─────────────────────────────────────────────────────────────────
def get_dashboard_stats():
    return _get("/dashboard/stats")

def get_users():
    return _get("/users")

def update_user(user_id: int, data: dict):
    return _put(f"/users/{user_id}", data)
