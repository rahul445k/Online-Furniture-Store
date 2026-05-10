"""
Furniture Bazar — Flask Backend
All API endpoints for products, users, orders, cart, reviews, wishlist
Same REST API contract as original design — GUI works unchanged.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify
from flask_cors import CORS
from database.db_setup import get_connection, hash_password, init_db, DB_PATH
import sqlite3

init_db()

app = Flask(__name__)
CORS(app)


def row_to_dict(row):
    return dict(row) if row else None

def rows_to_list(rows):
    return [dict(r) for r in rows]

def ok(**kwargs):
    return jsonify(kwargs)

def err(msg, code=400):
    return jsonify({"detail": msg}), code


# ── Root ──────────────────────────────────────────────────────────────────────
@app.route("/")
def root():
    return ok(message="Welcome to Furniture Bazar API", version="1.0.0")

@app.route("/health")
def health():
    return ok(status="ok", db=DB_PATH)


# ── Auth ──────────────────────────────────────────────────────────────────────
@app.route("/auth/register", methods=["POST"])
def register():
    d = request.json or {}
    if not all(d.get(k) for k in ["username","email","password"]):
        return err("username, email and password are required")
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO users (username,email,password_hash,full_name,phone,address)
            VALUES (?,?,?,?,?,?)
        """, (d["username"],d["email"],hash_password(d["password"]),
              d.get("full_name"),d.get("phone"),d.get("address")))
        conn.commit()
        return ok(message="Registration successful", username=d["username"])
    except sqlite3.IntegrityError:
        return err("Username or email already exists")
    finally:
        conn.close()


@app.route("/auth/login", methods=["POST"])
def login():
    d = request.json or {}
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username=? AND password_hash=?",
        (d.get("username"), hash_password(d.get("password","")))
    ).fetchone()
    conn.close()
    if not user:
        return err("Invalid credentials", 401)
    u = dict(user)
    u.pop("password_hash", None)
    return ok(message="Login successful", user=u)


# ── Users ─────────────────────────────────────────────────────────────────────
@app.route("/users")
def get_users():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id,username,email,full_name,phone,address,is_admin,created_at FROM users"
    ).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/users/<int:uid>")
def get_user(uid):
    conn = get_connection()
    row = conn.execute(
        "SELECT id,username,email,full_name,phone,address,is_admin,created_at FROM users WHERE id=?",(uid,)
    ).fetchone()
    conn.close()
    if not row: return err("User not found", 404)
    return jsonify(row_to_dict(row))

@app.route("/users/<int:uid>", methods=["PUT"])
def update_user(uid):
    d = request.json or {}
    allowed = {"full_name","phone","address","email"}
    updates = {k:v for k,v in d.items() if k in allowed and v is not None}
    if not updates: return err("No fields to update")
    conn = get_connection()
    set_clause = ", ".join(f"{k}=?" for k in updates)
    conn.execute(f"UPDATE users SET {set_clause} WHERE id=?", (*updates.values(), uid))
    conn.commit()
    conn.close()
    return ok(message="User updated successfully")


# ── Categories ────────────────────────────────────────────────────────────────
@app.route("/categories")
def get_categories():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/categories", methods=["POST"])
def create_category():
    d = request.json or {}
    if not d.get("name"): return err("name required")
    conn = get_connection()
    try:
        cur = conn.execute("INSERT INTO categories (name,description) VALUES (?,?)",
                           (d["name"], d.get("description")))
        conn.commit()
        return ok(message="Category created", id=cur.lastrowid)
    except sqlite3.IntegrityError:
        return err("Category already exists")
    finally:
        conn.close()

@app.route("/categories/<int:cid>", methods=["DELETE"])
def delete_category(cid):
    conn = get_connection()
    conn.execute("DELETE FROM categories WHERE id=?", (cid,))
    conn.commit()
    conn.close()
    return ok(message="Category deleted")


# ── Products ──────────────────────────────────────────────────────────────────
@app.route("/products")
def get_products():
    category_id = request.args.get("category_id", type=int)
    search      = request.args.get("search")
    min_price   = request.args.get("min_price", type=float)
    max_price   = request.args.get("max_price", type=float)
    in_stock    = request.args.get("in_stock","").lower() in ("true","1","yes")
    limit       = request.args.get("limit", 100, type=int)
    offset      = request.args.get("offset", 0, type=int)

    query = """
        SELECT p.*, c.name as category_name
        FROM products p LEFT JOIN categories c ON p.category_id=c.id
        WHERE p.is_active=1
    """
    params = []
    if category_id:
        query += " AND p.category_id=?"; params.append(category_id)
    if search:
        query += " AND (p.name LIKE ? OR p.description LIKE ?)"; params += [f"%{search}%"]*2
    if min_price is not None:
        query += " AND p.price>=?"; params.append(min_price)
    if max_price is not None:
        query += " AND p.price<=?"; params.append(max_price)
    if in_stock:
        query += " AND p.stock>0"
    query += " ORDER BY p.created_at DESC LIMIT ? OFFSET ?"
    params += [limit, offset]

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/products/<int:pid>")
def get_product(pid):
    conn = get_connection()
    row = conn.execute("""
        SELECT p.*,c.name as category_name FROM products p
        LEFT JOIN categories c ON p.category_id=c.id WHERE p.id=?
    """, (pid,)).fetchone()
    conn.close()
    if not row: return err("Product not found", 404)
    return jsonify(row_to_dict(row))

@app.route("/products", methods=["POST"])
def create_product():
    d = request.json or {}
    required = ["name","price","stock","category_id"]
    if not all(d.get(k) is not None for k in required):
        return err("name, price, stock, category_id required")
    conn = get_connection()
    cur = conn.execute("""
        INSERT INTO products (name,description,price,stock,category_id,image_url)
        VALUES (?,?,?,?,?,?)
    """, (d["name"],d.get("description"),d["price"],d["stock"],d["category_id"],d.get("image_url")))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return ok(message="Product created", id=new_id)

@app.route("/products/<int:pid>", methods=["PUT"])
def update_product(pid):
    d = request.json or {}
    allowed = {"name","description","price","stock","category_id","is_active"}
    updates = {k:v for k,v in d.items() if k in allowed and v is not None}
    if not updates: return err("No fields to update")
    conn = get_connection()
    set_clause = ", ".join(f"{k}=?" for k in updates)
    conn.execute(f"UPDATE products SET {set_clause} WHERE id=?", (*updates.values(), pid))
    conn.commit()
    conn.close()
    return ok(message="Product updated")

@app.route("/products/<int:pid>", methods=["DELETE"])
def delete_product(pid):
    conn = get_connection()
    conn.execute("UPDATE products SET is_active=0 WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    return ok(message="Product deactivated")


# ── Cart ──────────────────────────────────────────────────────────────────────
@app.route("/cart/<int:uid>")
def get_cart(uid):
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.id,c.quantity,c.added_at,
               p.id as product_id,p.name,p.price,p.image_url,p.stock,
               (c.quantity*p.price) as subtotal
        FROM cart c JOIN products p ON c.product_id=p.id WHERE c.user_id=?
    """, (uid,)).fetchall()
    conn.close()
    items = rows_to_list(rows)
    total = sum(i["subtotal"] for i in items)
    return jsonify({"items": items, "total": round(total,2), "count": len(items)})

@app.route("/cart", methods=["POST"])
def add_to_cart():
    d = request.json or {}
    conn = get_connection()
    existing = conn.execute(
        "SELECT id,quantity FROM cart WHERE user_id=? AND product_id=?",
        (d["user_id"],d["product_id"])
    ).fetchone()
    if existing:
        conn.execute("UPDATE cart SET quantity=? WHERE id=?",
                     (existing["quantity"]+d.get("quantity",1), existing["id"]))
    else:
        conn.execute("INSERT INTO cart (user_id,product_id,quantity) VALUES (?,?,?)",
                     (d["user_id"],d["product_id"],d.get("quantity",1)))
    conn.commit()
    conn.close()
    return ok(message="Cart updated")

@app.route("/cart/<int:cid>", methods=["PUT"])
def update_cart_item(cid):
    qty = request.args.get("quantity", type=int)
    if qty is None:
        qty = (request.json or {}).get("quantity")
    conn = get_connection()
    if qty is not None and int(qty) <= 0:
        conn.execute("DELETE FROM cart WHERE id=?", (cid,))
    else:
        conn.execute("UPDATE cart SET quantity=? WHERE id=?", (qty, cid))
    conn.commit()
    conn.close()
    return ok(message="Cart item updated")

@app.route("/cart/<int:cid>", methods=["DELETE"])
def remove_from_cart(cid):
    conn = get_connection()
    conn.execute("DELETE FROM cart WHERE id=?", (cid,))
    conn.commit()
    conn.close()
    return ok(message="Item removed from cart")

@app.route("/cart/user/<int:uid>", methods=["DELETE"])
def clear_cart(uid):
    conn = get_connection()
    conn.execute("DELETE FROM cart WHERE user_id=?", (uid,))
    conn.commit()
    conn.close()
    return ok(message="Cart cleared")


# ── Orders ────────────────────────────────────────────────────────────────────
@app.route("/orders")
def get_all_orders():
    conn = get_connection()
    rows = conn.execute("""
        SELECT o.*,u.username,u.full_name FROM orders o
        JOIN users u ON o.user_id=u.id ORDER BY o.created_at DESC
    """).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/orders/user/<int:uid>")
def get_user_orders(uid):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC", (uid,)
    ).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/orders/<int:oid>")
def get_order(oid):
    conn = get_connection()
    order = conn.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not order:
        conn.close()
        return err("Order not found", 404)
    items = conn.execute("""
        SELECT oi.*,p.name as product_name,p.image_url
        FROM order_items oi JOIN products p ON oi.product_id=p.id WHERE oi.order_id=?
    """, (oid,)).fetchall()
    conn.close()
    result = row_to_dict(order)
    result["items"] = rows_to_list(items)
    return jsonify(result)

@app.route("/orders", methods=["POST"])
def create_order():
    d = request.json or {}
    uid  = d.get("user_id")
    addr = d.get("shipping_address")
    if not uid or not addr: return err("user_id and shipping_address required")
    conn = get_connection()
    cart_items = conn.execute("""
        SELECT c.quantity,p.price,p.id as product_id,p.stock
        FROM cart c JOIN products p ON c.product_id=p.id WHERE c.user_id=?
    """, (uid,)).fetchall()
    if not cart_items:
        conn.close()
        return err("Cart is empty")
    total = sum(i["quantity"]*i["price"] for i in cart_items)
    cur = conn.execute("""
        INSERT INTO orders (user_id,total_amount,shipping_address,notes) VALUES (?,?,?,?)
    """, (uid, total, addr, d.get("notes")))
    oid = cur.lastrowid
    for item in cart_items:
        conn.execute("""
            INSERT INTO order_items (order_id,product_id,quantity,unit_price) VALUES (?,?,?,?)
        """, (oid, item["product_id"], item["quantity"], item["price"]))
        conn.execute("UPDATE products SET stock=stock-? WHERE id=?",
                     (item["quantity"], item["product_id"]))
    conn.execute("DELETE FROM cart WHERE user_id=?", (uid,))
    conn.commit()
    conn.close()
    return ok(message="Order placed successfully", order_id=oid, total=total)

@app.route("/orders/<int:oid>/status", methods=["PUT"])
def update_order_status(oid):
    d = request.json or {}
    status = d.get("status")
    valid  = ["Pending","Processing","Shipped","Delivered","Cancelled"]
    if status not in valid: return err(f"Invalid status. Choose from: {valid}")
    conn = get_connection()
    conn.execute("UPDATE orders SET status=? WHERE id=?", (status, oid))
    conn.commit()
    conn.close()
    return ok(message="Order status updated")


# ── Reviews ───────────────────────────────────────────────────────────────────
@app.route("/reviews/product/<int:pid>")
def get_reviews(pid):
    conn = get_connection()
    rows = conn.execute("""
        SELECT r.*,u.username,u.full_name FROM reviews r
        JOIN users u ON r.user_id=u.id
        WHERE r.product_id=? ORDER BY r.created_at DESC
    """, (pid,)).fetchall()
    conn.close()
    reviews = rows_to_list(rows)
    avg = sum(r["rating"] for r in reviews)/len(reviews) if reviews else 0
    return jsonify({"reviews": reviews, "average_rating": round(avg,1), "count": len(reviews)})

@app.route("/reviews", methods=["POST"])
def add_review():
    d = request.json or {}
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM reviews WHERE product_id=? AND user_id=?",
        (d["product_id"],d["user_id"])
    ).fetchone()
    if existing:
        conn.execute("UPDATE reviews SET rating=?,comment=? WHERE id=?",
                     (d["rating"],d.get("comment"),existing["id"]))
    else:
        conn.execute("INSERT INTO reviews (product_id,user_id,rating,comment) VALUES (?,?,?,?)",
                     (d["product_id"],d["user_id"],d["rating"],d.get("comment")))
    conn.commit()
    conn.close()
    return ok(message="Review submitted")


# ── Wishlist ──────────────────────────────────────────────────────────────────
@app.route("/wishlist/<int:uid>")
def get_wishlist(uid):
    conn = get_connection()
    rows = conn.execute("""
        SELECT w.id,w.added_at,p.id as product_id,p.name,p.price,p.image_url,p.stock
        FROM wishlist w JOIN products p ON w.product_id=p.id WHERE w.user_id=?
    """, (uid,)).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route("/wishlist", methods=["POST"])
def add_to_wishlist():
    d = request.json or {}
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM wishlist WHERE user_id=? AND product_id=?",
        (d["user_id"],d["product_id"])
    ).fetchone()
    if existing:
        conn.close()
        return ok(message="Already in wishlist")
    conn.execute("INSERT INTO wishlist (user_id,product_id) VALUES (?,?)",
                 (d["user_id"],d["product_id"]))
    conn.commit()
    conn.close()
    return ok(message="Added to wishlist")

@app.route("/wishlist/<int:wid>", methods=["DELETE"])
def remove_from_wishlist(wid):
    conn = get_connection()
    conn.execute("DELETE FROM wishlist WHERE id=?", (wid,))
    conn.commit()
    conn.close()
    return ok(message="Removed from wishlist")


# ── Dashboard ─────────────────────────────────────────────────────────────────
@app.route("/dashboard/stats")
def dashboard_stats():
    conn = get_connection()
    total_products = conn.execute("SELECT COUNT(*) as c FROM products WHERE is_active=1").fetchone()["c"]
    total_users    = conn.execute("SELECT COUNT(*) as c FROM users WHERE is_admin=0").fetchone()["c"]
    total_orders   = conn.execute("SELECT COUNT(*) as c FROM orders").fetchone()["c"]
    total_revenue  = conn.execute(
        "SELECT COALESCE(SUM(total_amount),0) as r FROM orders WHERE status!='Cancelled'"
    ).fetchone()["r"]
    pending_orders = conn.execute("SELECT COUNT(*) as c FROM orders WHERE status='Pending'").fetchone()["c"]
    low_stock      = conn.execute("SELECT COUNT(*) as c FROM products WHERE stock<=5 AND is_active=1").fetchone()["c"]
    recent_orders  = conn.execute("""
        SELECT o.id,o.total_amount,o.status,o.created_at,u.username FROM orders o
        JOIN users u ON o.user_id=u.id ORDER BY o.created_at DESC LIMIT 5
    """).fetchall()
    top_products   = conn.execute("""
        SELECT p.name,SUM(oi.quantity) as sold FROM order_items oi
        JOIN products p ON oi.product_id=p.id GROUP BY p.id ORDER BY sold DESC LIMIT 5
    """).fetchall()
    conn.close()
    return jsonify({
        "total_products":  total_products,
        "total_users":     total_users,
        "total_orders":    total_orders,
        "total_revenue":   round(total_revenue,2),
        "pending_orders":  pending_orders,
        "low_stock_count": low_stock,
        "recent_orders":   rows_to_list(recent_orders),
        "top_products":    rows_to_list(top_products),
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False, use_reloader=False)
