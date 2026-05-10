# 🪑 Furniture Bazar — Complete Desktop E-Commerce App

A full-stack furniture store desktop application built with **Python**, **Flask REST API**, **SQLite3**, and **Tkinter GUI**.

---

## 📁 Project Structure

```
furniture_bazar/
├── run.py                        ← ENTRY POINT — start here
├── pyproject.toml                ← uv dependencies config
├── README.md
│
├── backend/
│   └── main.py                   ← Flask REST API (28 endpoints)
│
├── database/
│   ├── db_setup.py               ← SQLite schema + 27 seeded products
│   └── furniture_bazar.db        ← Auto-created on first run
│
└── gui/
    ├── theme.py                  ← Colour palette, fonts, reusable widgets
    ├── api_client.py             ← HTTP wrappers for all backend calls
    ├── login_window.py           ← Login + Registration screen
    ├── main_app.py               ← Main window with sidebar navigation
    └── pages/
        ├── dashboard.py          ← Live stats, recent orders, quick actions
        ├── products.py           ← Browse / search / filter / review
        ├── cart.py               ← Cart management + checkout
        ├── orders.py             ← Order history + status timeline
        ├── wishlist.py           ← Saved products
        ├── profile.py            ← Edit profile + activity stats
        └── admin_panel.py        ← Admin: Products / Orders / Users / Categories
```

---

## ⚡ Quick Start

### 1 — Install dependencies

This project uses `uv` for dependency management and virtual environments.

```bash
# If uv is not installed:
# Windows: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# Mac/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies (creates virtual environment automatically)
uv sync
```

### 2 — Run

```bash
uv run run.py
```

The launcher will:
1. Start the **Flask backend** on `http://127.0.0.1:8000` (background thread)
2. Show a **splash screen** while the server warms up
3. Open the **Login window**

---

## 🔐 Default Credentials

| Role      | Username | Password  |
|-----------|----------|-----------|
| Admin     | admin    | admin123  |
| Customer  | demo     | demo123   |

---

## 🌐 REST API — 28 Endpoints

| Method | Endpoint                       | Description                  |
|--------|--------------------------------|------------------------------|
| GET    | /health                        | Server health check          |
| POST   | /auth/register                 | Register new user            |
| POST   | /auth/login                    | Login                        |
| GET    | /users                         | List all users (admin)       |
| GET    | /users/{id}                    | Get user by ID               |
| PUT    | /users/{id}                    | Update user profile          |
| GET    | /categories                    | List categories              |
| POST   | /categories                    | Create category              |
| DELETE | /categories/{id}               | Delete category              |
| GET    | /products                      | List products (with filters) |
| GET    | /products/{id}                 | Get single product           |
| POST   | /products                      | Create product               |
| PUT    | /products/{id}                 | Update product               |
| DELETE | /products/{id}                 | Deactivate product           |
| GET    | /cart/{user_id}                | Get user's cart              |
| POST   | /cart                          | Add item to cart             |
| PUT    | /cart/{id}                     | Update cart quantity         |
| DELETE | /cart/{id}                     | Remove cart item             |
| DELETE | /cart/user/{user_id}           | Clear entire cart            |
| GET    | /orders                        | All orders (admin)           |
| GET    | /orders/user/{user_id}         | User's orders                |
| GET    | /orders/{id}                   | Order detail with items      |
| POST   | /orders                        | Place order (from cart)      |
| PUT    | /orders/{id}/status            | Update order status          |
| GET    | /reviews/product/{product_id}  | Product reviews + avg rating |
| POST   | /reviews                       | Submit / update review       |
| GET    | /wishlist/{user_id}            | User's wishlist              |
| POST   | /wishlist                      | Add to wishlist              |
| DELETE | /wishlist/{id}                 | Remove from wishlist         |
| GET    | /dashboard/stats               | Admin dashboard stats        |

### Product Filters (query params)
`GET /products?search=sofa&category_id=1&min_price=5000&max_price=50000&in_stock=true`

---

## 🗄 Database Schema

**8 Tables:** `categories`, `products`, `users`, `orders`, `order_items`, `cart`, `reviews`, `wishlist`

**27 seeded products** across 6 categories (Living Room, Bedroom, Dining Room, Office, Outdoor, Storage)

---

## ✨ Features

### Customer Side
- Register / Login with secure SHA-256 password hashing
- Browse 27 furniture products with live search, category filter, price range
- Sortable product table with stock status badges
- Full product detail dialog with description + customer reviews
- Add to cart with quantity picker; adjust or remove items
- Checkout with shipping address + order notes
- Order history with visual status timeline (Pending → Delivered)
- Wishlist — save, move to cart, remove
- Star rating + comment reviews (one per product, editable)
- Profile editor (name, email, phone, address)
- Personal activity stats (orders, wishlist count)

### Admin Side (admin / admin123)
- Dashboard: 6 stat cards (products, customers, orders, revenue, pending, low stock)
- Recent orders list + top-selling products
- **Products tab** — add, edit, deactivate; inline search
- **Orders tab** — view all orders, filter by status, update status
- **Users tab** — view all registered users; searchable
- **Categories tab** — add, delete categories with inline form

---

## 🛠 Tech Stack

| Layer      | Technology         |
|------------|--------------------|
| GUI        | Tkinter (Python)   |
| Backend    | Flask 3.x          |
| Database   | SQLite3 (built-in) |
| HTTP Client| requests           |
| Auth       | SHA-256 hashing    |
| Threading  | Python threading   |
