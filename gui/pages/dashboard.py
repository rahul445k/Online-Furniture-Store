"""
Dashboard Page — live stats, recent orders, top products, quick actions
"""
import tkinter as tk
from tkinter import ttk
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class DashboardPage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user     = user
        self.navigate = navigate
        self._build()
        self.after(100, self._load)

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        # ── Page header ──
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))

        left_hdr = tk.Frame(hdr, bg=BG_MAIN)
        left_hdr.pack(side="left")
        name = self.user.get("full_name") or self.user.get("username", "User")
        tk.Label(left_hdr, text=f"Good day, {name}! 👋",
                 font=FONT_TITLE, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w")
        tk.Label(left_hdr, text="Here's what's happening in your store today.",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_MAIN).pack(anchor="w")

        make_button(hdr, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, pady=6, padx=14).pack(side="right")

        # ── Stat cards row ──
        self.stats_row = tk.Frame(self, bg=BG_MAIN)
        self.stats_row.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))

        # ── Middle section: recent orders + top products ──
        mid = tk.Frame(self, bg=BG_MAIN)
        mid.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_MD))

        # Recent orders (left ~60%)
        left = tk.Frame(mid, bg=BG_MAIN)
        left.pack(side="left", fill="both", expand=True, padx=(0, PAD_MD))

        lo_hdr = tk.Frame(left, bg=BG_MAIN)
        lo_hdr.pack(fill="x", pady=(0, 6))
        tk.Label(lo_hdr, text="Recent Orders", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        tk.Button(lo_hdr, text="View All →", font=FONT_SMALL,
                  fg=SECONDARY, bg=BG_MAIN, relief="flat", cursor="hand2",
                  command=lambda: self.navigate("orders")).pack(side="right")

        orders_card = make_card(left)
        orders_card.pack(fill="both", expand=True)
        self.orders_tree = self._tree(orders_card,
            ("Order #", "Customer", "Amount", "Status", "Date"),
            (70, 120, 100, 100, 140))
        self._colour_tags(self.orders_tree)

        # Top products (right ~38%)
        right = tk.Frame(mid, bg=BG_MAIN, width=260)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        tk.Label(right, text="Top Products", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w", pady=(0, 6))
        top_card = make_card(right)
        top_card.pack(fill="both", expand=True)
        self.top_tree = self._tree(top_card,
            ("Product", "Sold"), (180, 60))

        # ── Quick actions ──
        qa = tk.Frame(self, bg=BG_MAIN)
        qa.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))
        tk.Label(qa, text="Quick Actions", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w", pady=(0, 8))
        row = tk.Frame(qa, bg=BG_MAIN)
        row.pack(fill="x")
        btns = [
            ("🛋️  Browse Products",  "products",  SECONDARY),
            ("🛒  Shopping Cart",    "cart",      INFO),
            ("📦  My Orders",        "orders",    SUCCESS),
            ("❤️   Wishlist",        "wishlist",  DANGER),
            ("👤  My Profile",       "profile",   PRIMARY),
        ]
        if self.user.get("is_admin"):
            btns.append(("⚙️  Admin Panel", "admin", "#8E44AD"))
        for label, page, color in btns:
            make_button(row, label, lambda p=page: self.navigate(p),
                        bg=color, padx=12, pady=8).pack(side="left", padx=(0, 8))

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _tree(self, parent, cols, widths, height=8):
        tree = ttk.Treeview(parent, columns=cols, show="headings",
                            height=height, selectmode="browse")
        for col, w in zip(cols, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, minwidth=40, anchor="w")
        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=2, pady=2)
        return tree

    def _colour_tags(self, tree):
        tree.tag_configure("Pending",    foreground=WARNING)
        tree.tag_configure("Processing", foreground=INFO)
        tree.tag_configure("Shipped",    foreground=SECONDARY)
        tree.tag_configure("Delivered",  foreground=SUCCESS)
        tree.tag_configure("Cancelled",  foreground=DANGER)

    # ── Data load ─────────────────────────────────────────────────────────────
    def _load(self):
        for w in self.stats_row.winfo_children():
            w.destroy()

        try:
            data = api.get_dashboard_stats()
        except Exception as e:
            tk.Label(self.stats_row, text=f"⚠  {e}",
                     font=FONT_BODY, fg=DANGER, bg=BG_MAIN).pack()
            return

        stats = [
            ("📦 Products",  data["total_products"],          PRIMARY),
            ("👥 Customers", data["total_users"],             INFO),
            ("🧾 Orders",    data["total_orders"],            SUCCESS),
            ("💰 Revenue",   f"₹{data['total_revenue']:,.0f}", SECONDARY),
            ("⏳ Pending",   data["pending_orders"],          WARNING),
            ("⚠  Low Stock", data["low_stock_count"],         DANGER),
        ]
        for label, val, color in stats:
            c = stat_card(self.stats_row, label, val, color)
            c.pack(side="left", expand=True, fill="x", padx=4, ipady=4)

        # Recent orders
        self.orders_tree.delete(*self.orders_tree.get_children())
        for o in data.get("recent_orders", []):
            status = o.get("status", "Pending")
            self.orders_tree.insert("", "end", values=(
                f"#{o['id']}",
                o.get("username", ""),
                f"₹{o['total_amount']:,.0f}",
                status,
                o.get("created_at", "")[:16],
            ), tags=(status,))

        # Top products
        self.top_tree.delete(*self.top_tree.get_children())
        for i, p in enumerate(data.get("top_products", []), 1):
            self.top_tree.insert("", "end", values=(
                f"{i}. {p['name']}", p.get("sold", 0)))
