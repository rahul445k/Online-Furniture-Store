"""
Database setup and initialization for Furniture Bazar
SQLite3 — tables: users, products, categories, orders,
          order_items, cart, reviews, wishlist
"""
import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "furniture_bazar.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    conn = get_connection()
    cur  = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL UNIQUE,
            description TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            description TEXT,
            price       REAL    NOT NULL,
            stock       INTEGER DEFAULT 0,
            category_id INTEGER,
            image_url   TEXT,
            is_active   INTEGER DEFAULT 1,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    NOT NULL UNIQUE,
            email         TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            full_name     TEXT,
            phone         TEXT,
            address       TEXT,
            is_admin      INTEGER DEFAULT 0,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER NOT NULL,
            total_amount     REAL    NOT NULL,
            status           TEXT    DEFAULT 'Pending',
            shipping_address TEXT,
            notes            TEXT,
            created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id   INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER NOT NULL,
            unit_price REAL    NOT NULL,
            FOREIGN KEY (order_id)   REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER DEFAULT 1,
            added_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)    REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id    INTEGER NOT NULL,
            rating     INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            comment    TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (user_id)    REFERENCES users(id)
        )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS wishlist (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            added_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)    REFERENCES users(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )""")

    # ── Seed data ────────────────────────────────────────────────────────────
    categories = [
        ("Living Room",  "Sofas, coffee tables, TV units and more"),
        ("Bedroom",      "Beds, wardrobes, bedside tables"),
        ("Dining Room",  "Dining sets, chairs, cabinets"),
        ("Office",       "Desks, ergonomic chairs, storage"),
        ("Outdoor",      "Garden benches, patio sets"),
        ("Storage",      "Bookshelves, cabinets, drawers"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO categories (name, description) VALUES (?,?)",
        categories)

    # Admin user
    cur.execute("""
        INSERT OR IGNORE INTO users
          (username, email, password_hash, full_name, is_admin)
        VALUES ('admin','admin@furniturebazar.com',?,  'Administrator', 1)
    """, (hash_password("admin123"),))

    # Demo customer
    cur.execute("""
        INSERT OR IGNORE INTO users
          (username, email, password_hash, full_name, phone, address)
        VALUES ('demo','demo@example.com',?,
                'Demo Customer','9876543210',
                '42 Gandhi Nagar, Mumbai – 400001')
    """, (hash_password("demo123"),))

    # Fetch category IDs
    def cid(name):
        return cur.execute(
            "SELECT id FROM categories WHERE name=?", (name,)).fetchone()["id"]

    products = [
        # Living Room
        ("Royal 5-Seater Sofa",      "Premium velvet fabric, solid wood frame",                     45999, 10, cid("Living Room")),
        ("L-Shape Corner Sofa",      "Modern sectional with chaise lounge, washable cover",         38500,  5, cid("Living Room")),
        ("Wooden Coffee Table",      "Sheesham wood coffee table with lower shelf",                  8999, 20, cid("Living Room")),
        ("TV Unit with Storage",     "Wall-mounted TV unit, 3 cabinets, LED strip ready",           14500,  9, cid("Living Room")),
        ("Recliner Armchair",        "Plush leather recliner with footrest and cupholder",          22000,  4, cid("Living Room")),
        ("Accent Side Table",        "Marble top accent table on gold hairpin legs",                 4200, 18, cid("Living Room")),
        # Bedroom
        ("King Size Bed with Storage","Solid teak king bed with hydraulic storage",                 32000,  8, cid("Bedroom")),
        ("Queen Size Platform Bed",   "Upholstered headboard, slatted base, no box needed",        24500,  6, cid("Bedroom")),
        ("4-Door Sliding Wardrobe",   "Mirror-front sliding doors, 4 sections, built-in lights",   28500,  5, cid("Bedroom")),
        ("Bedside Table Set of 2",    "Walnut finish, 2 drawers each, USB charging port",           6800, 22, cid("Bedroom")),
        ("Chest of Drawers – 5 Dr",   "Solid mango wood, 5 deep drawers, antique brass handles",   11500, 12, cid("Bedroom")),
        ("Dressing Table with Mirror","Full-length mirror, 6 drawers, cushioned stool included",   15000,  7, cid("Bedroom")),
        # Dining Room
        ("6-Seater Dining Set",       "Teak table + 6 cushioned chairs, foldable leaf",            54000,  3, cid("Dining Room")),
        ("4-Seater Glass Dining",     "Tempered glass top, chrome legs, 4 PU chairs",              26500,  6, cid("Dining Room")),
        ("Dining Chair (per piece)",  "Solid wood dining chair with padded seat – set price",       3200, 30, cid("Dining Room")),
        ("Bar Cabinet",               "Display cabinet with glass doors, wine rack, drawer",        18000,  5, cid("Dining Room")),
        # Office
        ("Executive Study Desk",      "Large L-shaped desk with keyboard tray, cable mgmt",        16000, 11, cid("Office")),
        ("Ergonomic Mesh Chair",      "Lumbar support, adjustable armrests, tilt lock",            18500, 14, cid("Office")),
        ("3-Drawer Filing Cabinet",   "Steel filing cabinet, A4 foolscap, lockable top drawer",    8200, 10, cid("Office")),
        ("Standing Desk Converter",   "Sit-stand riser, dual monitor, quick-release",              11000,  8, cid("Office")),
        # Outdoor
        ("Teak Garden Bench 2-Seat",  "FSC teak, weather-resistant, brass fittings",               9800,  7, cid("Outdoor")),
        ("Rattan Patio Set 4-pc",     "All-weather wicker, 1 sofa + 2 chairs + table",            32000,  4, cid("Outdoor")),
        ("Hammock with Stand",        "Double hammock, powder-coated steel stand, bag incl.",       7500,  9, cid("Outdoor")),
        # Storage
        ("5-Tier Bookshelf",          "Pine wood, adjustable shelves, can wall-anchor",             6500, 16, cid("Storage")),
        ("Floating Wall Shelves ×3",  "Set of 3 oak floating shelves with hidden brackets",        3800, 25, cid("Storage")),
        ("Shoe Rack Cabinet",         "4-tier shoe cabinet, flip-door, holds 16 pairs",            5500, 14, cid("Storage")),
        ("Hallway Storage Bench",     "Shoe bench + coat hooks + 2 wicker baskets",                7200, 10, cid("Storage")),
    ]
    cur.executemany("""
        INSERT OR IGNORE INTO products
          (name, description, price, stock, category_id)
        VALUES (?,?,?,?,?)
    """, products)

    conn.commit()
    conn.close()
    print(f"[DB] Initialized → {DB_PATH}")


if __name__ == "__main__":
    init_db()
