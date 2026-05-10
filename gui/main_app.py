"""
Main Application Window — Furniture Bazar
Sidebar navigation + content area routing
"""
import tkinter as tk
from tkinter import messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gui.theme import *
from gui.pages.dashboard   import DashboardPage
from gui.pages.products    import ProductsPage
from gui.pages.cart        import CartPage
from gui.pages.orders      import OrdersPage
from gui.pages.wishlist    import WishlistPage
from gui.pages.profile     import ProfilePage
from gui.pages.admin_panel import AdminPanel


NAV_ITEMS = [
    ("🏠  Dashboard",   "dashboard"),
    ("🛋️  Products",    "products"),
    ("🛒  My Cart",     "cart"),
    ("📦  My Orders",   "orders"),
    ("❤️   Wishlist",   "wishlist"),
    ("👤  Profile",     "profile"),
]
ADMIN_ITEMS = [
    ("⚙️   Admin Panel", "admin"),
]


class MainApp:
    def __init__(self, root, user: dict):
        self.root  = root
        self.user  = user
        self.current_page = None
        self.page_frames  = {}
        self.nav_buttons  = {}

        self.root.title("Furniture Bazar")
        self.root.geometry("1280x760")
        self.root.minsize(1100, 680)
        self.root.configure(bg=BG_MAIN)
        self._center()
        apply_ttk_theme()
        self._build()
        self._show_page("dashboard")

    def _center(self):
        self.root.update_idletasks()
        w, h = 1280, 760
        x = (self.root.winfo_screenwidth()  - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        self._build_sidebar()
        self._build_content()

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo area
        logo = tk.Frame(self.sidebar, bg=SECONDARY, height=70)
        logo.pack(fill="x")
        logo.pack_propagate(False)
        tk.Label(logo, text="🪑 Furniture Bazar",
                 font=("Helvetica", 13, "bold"),
                 fg=TEXT_LIGHT, bg=SECONDARY).pack(expand=True)

        # User info
        user_bar = tk.Frame(self.sidebar, bg=HOVER, pady=10)
        user_bar.pack(fill="x")
        name = self.user.get("full_name") or self.user.get("username", "User")
        role = "Admin" if self.user.get("is_admin") else "Customer"
        tk.Label(user_bar, text=f"👤 {name[:18]}",
                 font=FONT_H3, fg=TEXT_LIGHT, bg=HOVER).pack()
        tk.Label(user_bar, text=role, font=FONT_SMALL,
                 fg=ACCENT, bg=HOVER).pack()

        # Separator
        tk.Frame(self.sidebar, bg="#3d5166", height=1).pack(fill="x", padx=16, pady=8)

        # Nav buttons
        items = NAV_ITEMS[:]
        if self.user.get("is_admin"):
            items += ADMIN_ITEMS

        for label, page_id in items:
            btn = tk.Button(
                self.sidebar, text=f"  {label}",
                font=FONT_BODY, fg="#CCCCCC",
                bg=BG_SIDEBAR, activebackground=HOVER,
                activeforeground=TEXT_LIGHT,
                relief="flat", anchor="w", cursor="hand2",
                padx=16, pady=12,
                command=lambda p=page_id: self._show_page(p)
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=HOVER, fg=TEXT_LIGHT)
                     if b != self.nav_buttons.get(self.current_page) else None)
            btn.bind("<Leave>", lambda e, b=btn, p=page_id: b.config(
                bg=SECONDARY if p == self.current_page else BG_SIDEBAR,
                fg=TEXT_LIGHT if p == self.current_page else "#CCCCCC"))
            self.nav_buttons[page_id] = btn

        # Bottom logout
        tk.Frame(self.sidebar, bg="#3d5166", height=1).pack(
            side="bottom", fill="x", padx=16, pady=(0, 4))
        tk.Button(
            self.sidebar, text="  🚪  Logout",
            font=FONT_BODY, fg="#FF8888",
            bg=BG_SIDEBAR, activebackground=DANGER,
            activeforeground=TEXT_LIGHT,
            relief="flat", anchor="w", cursor="hand2",
            padx=16, pady=12,
            command=self._logout
        ).pack(side="bottom", fill="x")

    def _build_content(self):
        self.content_area = tk.Frame(self.root, bg=BG_MAIN)
        self.content_area.pack(side="right", fill="both", expand=True)

    # ── Page routing ──────────────────────────────────────────────────────────
    def _show_page(self, page_id: str):
        # Deactivate old button
        if self.current_page and self.current_page in self.nav_buttons:
            self.nav_buttons[self.current_page].config(
                bg=BG_SIDEBAR, fg="#CCCCCC")

        # Activate new
        if page_id in self.nav_buttons:
            self.nav_buttons[page_id].config(bg=SECONDARY, fg=TEXT_LIGHT)

        # Destroy previous page frame
        for w in self.content_area.winfo_children():
            w.destroy()

        self.current_page = page_id
        kwargs = dict(parent=self.content_area, user=self.user,
                      navigate=self._show_page)

        page_map = {
            "dashboard": DashboardPage,
            "products":  ProductsPage,
            "cart":      CartPage,
            "orders":    OrdersPage,
            "wishlist":  WishlistPage,
            "profile":   ProfilePage,
            "admin":     AdminPanel,
        }
        cls = page_map.get(page_id)
        if cls:
            frame = cls(**kwargs)
            frame.pack(fill="both", expand=True)

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            # Restart login
            import subprocess, sys
            subprocess.Popen([sys.executable,
                              os.path.join(os.path.dirname(os.path.dirname(
                                  os.path.abspath(__file__))), "run.py")])
