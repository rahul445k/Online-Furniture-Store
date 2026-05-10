"""
Admin Panel — Products / Orders / Users / Categories management
Accessible only to admin users.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class AdminPanel(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user     = user
        self.navigate = navigate

        if not user.get("is_admin"):
            # Access denied
            tk.Label(self, text="⛔", font=("Helvetica", 64),
                     fg=DANGER, bg=BG_MAIN).pack(pady=(80, 8))
            tk.Label(self, text="Access Denied",
                     font=FONT_H1, fg=DANGER, bg=BG_MAIN).pack()
            tk.Label(self, text="This section is for administrators only.",
                     font=FONT_BODY, fg=TEXT_MUTED, bg=BG_MAIN).pack()
            return

        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text="⚙️  Admin Panel", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        tk.Label(hdr, text=f"Logged in as: {self.user.get('username','')}",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_MAIN).pack(side="right")

        # Notebook
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_LG))

        self.tabs = {
            "products":   ProductsTab(nb, self.user),
            "orders":     OrdersTab(nb, self.user),
            "users":      UsersTab(nb, self.user),
            "categories": CategoriesTab(nb, self.user),
        }
        nb.add(self.tabs["products"],   text="  🛋️  Products  ")
        nb.add(self.tabs["orders"],     text="  📦  Orders  ")
        nb.add(self.tabs["users"],      text="  👥  Users  ")
        nb.add(self.tabs["categories"], text="  🗂  Categories  ")

        def on_tab_change(event):
            idx = nb.index(nb.select())
            tab_list = list(self.tabs.values())
            tab_list[idx]._load()

        nb.bind("<<NotebookTabChanged>>", on_tab_change)
        # Load first tab immediately
        self.after(100, self.tabs["products"]._load)


# ─────────────────────────────────────────────────────────────────────────────
# Products Tab
# ─────────────────────────────────────────────────────────────────────────────
class ProductsTab(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_MAIN)
        self.user       = user
        self.products   = []
        self.categories = []
        self._build()

    def _build(self):
        # Action bar
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_MD, pady=PAD_MD)

        # Search
        self.search_var = tk.StringVar()
        se = make_entry(abar, width=20)
        se.config(textvariable=self.search_var)
        se.pack(side="left", ipady=5, padx=(0, 6))
        self.search_var.trace_add("write", lambda *_: self._apply_search())

        make_button(abar, "➕  Add Product", self._add,
                    bg=SUCCESS, padx=12, pady=6).pack(side="left", padx=(0, 6))
        make_button(abar, "✏️  Edit",         self._edit,
                    bg=INFO,    padx=12, pady=6).pack(side="left", padx=(0, 6))
        make_button(abar, "🗑  Deactivate",   self._delete,
                    bg=DANGER,  padx=12, pady=6).pack(side="left", padx=(0, 6))
        make_button(abar, "↻  Refresh",      self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, padx=10, pady=6).pack(side="right")
        self.count_lbl = tk.Label(abar, text="", font=FONT_SMALL,
                                   fg=TEXT_MUTED, bg=BG_MAIN)
        self.count_lbl.pack(side="right", padx=8)

        # Table
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_MD, pady=(0, PAD_MD))

        cols   = ("ID", "Name", "Category", "Price (₹)", "Stock", "Active")
        widths = (50, 220, 120, 100, 70, 70)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        self.tree.column("Price (₹)", anchor="center")
        self.tree.column("Stock",     anchor="center")
        self.tree.column("Active",    anchor="center")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _: self._edit())
        self.tree.tag_configure("inactive", foreground=TEXT_MUTED)
        self.tree.tag_configure("lowstock", foreground=WARNING)

    def _load(self):
        try:
            self.categories = api.get_categories()
            self.products   = api.get_products()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._populate(self.products)

    def _populate(self, products):
        self.tree.delete(*self.tree.get_children())
        for p in products:
            active   = "✅" if p.get("is_active", 1) else "❌"
            tag      = "lowstock" if 0 < p["stock"] <= 5 else ""
            self.tree.insert("", "end", iid=p["id"], values=(
                p["id"], p["name"],
                p.get("category_name", ""),
                f"{p['price']:,.0f}",
                p["stock"], active,
            ), tags=(tag,) if tag else ())
        self.count_lbl.config(text=f"{len(products)} products")

    def _apply_search(self):
        q = self.search_var.get().lower()
        if not q:
            self._populate(self.products)
            return
        filtered = [p for p in self.products
                    if q in p["name"].lower()
                    or q in (p.get("category_name") or "").lower()]
        self._populate(filtered)

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a product first.")
            return None
        pid = int(sel[0])
        return next((p for p in self.products if p["id"] == pid), None)

    def _add(self):
        ProductFormDialog(self, self.categories, on_save=self._load)

    def _edit(self):
        p = self._selected()
        if p:
            ProductFormDialog(self, self.categories, product=p, on_save=self._load)

    def _delete(self):
        p = self._selected()
        if not p: return
        if messagebox.askyesno("Confirm", f"Deactivate '{p['name']}'?"):
            try:
                api.delete_product(p["id"])
                self._load()
                messagebox.showinfo("Done", "Product deactivated.")
            except Exception as e:
                messagebox.showerror("Error", str(e))


class ProductFormDialog(tk.Toplevel):
    def __init__(self, parent, categories, product=None, on_save=None):
        super().__init__(parent)
        self.categories = categories
        self.product    = product
        self.on_save    = on_save
        edit = product is not None
        self.title("Edit Product" if edit else "Add New Product")
        self.geometry("520x500")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self,
                 text="Edit Product" if self.product else "Add New Product",
                 font=FONT_H1, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            padx=PAD_LG, pady=(PAD_LG, PAD_MD), anchor="w")

        card = make_card(self)
        card.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))
        fi = tk.Frame(card, bg=BG_CARD, padx=PAD_LG, pady=PAD_LG)
        fi.pack(fill="x")

        p = self.product or {}

        def field(label, val="", required=False):
            r = tk.Label(fi, text=label + (" *" if required else ""),
                         font=FONT_H3, fg=TEXT_MUTED, bg=BG_CARD, anchor="w")
            r.pack(fill="x", pady=(8, 2))
            e = make_entry(fi, width=50)
            if val: e.insert(0, str(val))
            e.pack(fill="x", ipady=6)
            return e

        self.e_name  = field("Product Name",  p.get("name", ""), required=True)
        self.e_desc  = field("Description",   p.get("description", ""))

        # Price and Stock side by side
        ps_row = tk.Frame(fi, bg=BG_CARD)
        ps_row.pack(fill="x", pady=(8, 0))
        left = tk.Frame(ps_row, bg=BG_CARD)
        left.pack(side="left", fill="x", expand=True, padx=(0, 8))
        right = tk.Frame(ps_row, bg=BG_CARD)
        right.pack(side="left", fill="x", expand=True)

        tk.Label(left, text="Price (₹) *", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD, anchor="w").pack(fill="x", pady=(0, 2))
        self.e_price = make_entry(left, width=20)
        self.e_price.insert(0, str(p.get("price", "")))
        self.e_price.pack(fill="x", ipady=6)

        tk.Label(right, text="Stock *", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD, anchor="w").pack(fill="x", pady=(0, 2))
        self.e_stock = make_entry(right, width=20)
        self.e_stock.insert(0, str(p.get("stock", "")))
        self.e_stock.pack(fill="x", ipady=6)

        # Category
        tk.Label(fi, text="Category *", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD, anchor="w").pack(fill="x", pady=(10, 2))
        self.cat_var = tk.StringVar()
        cat_names = [c["name"] for c in self.categories]
        self.cat_combo = ttk.Combobox(fi, textvariable=self.cat_var,
                                      values=cat_names, state="readonly",
                                      font=FONT_BODY)
        if p.get("category_name") and p["category_name"] in cat_names:
            self.cat_combo.set(p["category_name"])
        elif cat_names:
            self.cat_combo.set(cat_names[0])
        self.cat_combo.pack(fill="x", ipady=5)

        # Buttons
        btns = tk.Frame(self, bg=BG_MAIN)
        btns.pack(fill="x", padx=PAD_LG, pady=PAD_MD)
        make_button(btns, "💾  Save", self._save,
                    bg=SUCCESS, padx=20, pady=8).pack(side="left", padx=(0, 8))
        make_button(btns, "Cancel",  self.destroy,
                    bg=TEXT_MUTED, padx=16, pady=8).pack(side="left")

    def _save(self):
        name  = self.e_name.get().strip()
        desc  = self.e_desc.get().strip()
        price_s = self.e_price.get().strip()
        stock_s = self.e_stock.get().strip()
        cat_name = self.cat_var.get()
        cat_id   = next((c["id"] for c in self.categories
                         if c["name"] == cat_name), None)

        errors = []
        if not name:    errors.append("Product name is required.")
        if not price_s: errors.append("Price is required.")
        if not stock_s: errors.append("Stock is required.")
        if not cat_id:  errors.append("Category is required.")
        if errors:
            messagebox.showwarning("Validation", "\n".join(errors), parent=self)
            return

        try:
            price = float(price_s)
            stock = int(stock_s)
            if price < 0:  raise ValueError("Price must be positive")
            if stock < 0:  raise ValueError("Stock must be >= 0")
        except ValueError as e:
            messagebox.showwarning("Invalid Input", str(e), parent=self)
            return

        data = {"name": name, "description": desc or None,
                "price": price, "stock": stock, "category_id": cat_id}
        try:
            if self.product:
                api.update_product(self.product["id"], data)
                messagebox.showinfo("Updated ✅", "Product updated successfully!", parent=self)
            else:
                result = api.create_product(data)
                messagebox.showinfo("Created ✅",
                    f"Product created (ID: {result.get('id')})!", parent=self)
            if self.on_save: self.on_save()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)


# ─────────────────────────────────────────────────────────────────────────────
# Orders Tab
# ─────────────────────────────────────────────────────────────────────────────
class OrdersTab(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_MAIN)
        self.user   = user
        self.orders = []
        self._build()

    def _build(self):
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_MD, pady=PAD_MD)
        self.status_filter = tk.StringVar(value="All")
        for s in ["All", "Pending", "Processing", "Shipped", "Delivered", "Cancelled"]:
            tk.Radiobutton(abar, text=s, variable=self.status_filter,
                           value=s, bg=BG_MAIN, font=FONT_SMALL,
                           cursor="hand2",
                           command=self._apply_filter).pack(side="left", padx=3)
        make_button(abar, "✏️  Update Status", self._update_status,
                    bg=INFO, padx=12, pady=6).pack(side="right", padx=(6, 0))
        make_button(abar, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, padx=10, pady=6).pack(side="right")

        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_MD, pady=(0, PAD_MD))

        cols   = ("Order #", "Customer", "Total (₹)", "Status", "Date", "Address")
        widths = (70, 130, 100, 110, 140, 200)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        STATUS_COLORS = {
            "Pending": WARNING, "Processing": INFO,
            "Shipped": SECONDARY, "Delivered": SUCCESS, "Cancelled": DANGER,
        }
        for s, c in STATUS_COLORS.items():
            self.tree.tag_configure(s, foreground=c)

    def _load(self):
        try:
            self.orders = api.get_all_orders()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._apply_filter()

    def _apply_filter(self):
        f = self.status_filter.get()
        filtered = self.orders if f == "All" else [o for o in self.orders if o.get("status") == f]
        self.tree.delete(*self.tree.get_children())
        for o in filtered:
            status = o.get("status", "Pending")
            self.tree.insert("", "end", iid=o["id"], values=(
                f"#{o['id']}",
                o.get("username", ""),
                f"{o['total_amount']:,.0f}",
                status,
                o.get("created_at", "")[:16],
                (o.get("shipping_address") or "")[:40],
            ), tags=(status,))

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an order first.")
            return None
        return int(sel[0])

    def _update_status(self):
        oid = self._selected_id()
        if not oid: return
        OrderStatusDialog(self, oid, on_save=self._load)


class OrderStatusDialog(tk.Toplevel):
    STATUSES = ["Pending", "Processing", "Shipped", "Delivered", "Cancelled"]

    def __init__(self, parent, order_id, on_save):
        super().__init__(parent)
        self.order_id = order_id
        self.on_save  = on_save
        self.title(f"Update Order #{order_id} Status")
        self.geometry("340x200")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text=f"Update Status",
                 font=FONT_H1, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            padx=PAD_LG, pady=(PAD_LG, 4), anchor="w")
        tk.Label(self, text=f"Order #{self.order_id}",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_MAIN).pack(
            padx=PAD_LG, anchor="w")

        self.status_var = tk.StringVar(value="Pending")
        combo = ttk.Combobox(self, textvariable=self.status_var,
                             values=self.STATUSES, state="readonly",
                             font=FONT_BODY, width=28)
        combo.pack(padx=PAD_LG, pady=PAD_LG)

        btns = tk.Frame(self, bg=BG_MAIN)
        btns.pack(fill="x", padx=PAD_LG, pady=(0, PAD_LG))
        make_button(btns, "✅  Update", self._save,
                    bg=SUCCESS, padx=20, pady=8).pack(side="left", padx=(0, 8))
        make_button(btns, "Cancel", self.destroy,
                    bg=TEXT_MUTED, padx=14, pady=8).pack(side="left")

    def _save(self):
        try:
            api.update_order_status(self.order_id, self.status_var.get())
            messagebox.showinfo("Updated ✅", "Order status updated!", parent=self)
            if self.on_save: self.on_save()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)


# ─────────────────────────────────────────────────────────────────────────────
# Users Tab
# ─────────────────────────────────────────────────────────────────────────────
class UsersTab(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_MAIN)
        self.user  = user
        self.users = []
        self._build()

    def _build(self):
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_MD, pady=PAD_MD)
        self.search_var = tk.StringVar()
        se = make_entry(abar, width=24)
        se.config(textvariable=self.search_var)
        se.pack(side="left", ipady=5, padx=(0, 8))
        self.search_var.trace_add("write", lambda *_: self._apply_search())
        make_button(abar, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, padx=10, pady=6).pack(side="right")
        self.count_lbl = tk.Label(abar, text="", font=FONT_SMALL,
                                   fg=TEXT_MUTED, bg=BG_MAIN)
        self.count_lbl.pack(side="right", padx=8)

        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_MD, pady=(0, PAD_MD))

        cols   = ("ID", "Username", "Full Name", "Email", "Phone", "Role", "Joined")
        widths = (50, 110, 150, 190, 110, 80, 110)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("admin", foreground=SECONDARY)

    def _load(self):
        try:
            self.users = api.get_users()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._populate(self.users)

    def _populate(self, users):
        self.tree.delete(*self.tree.get_children())
        for u in users:
            tag = "admin" if u.get("is_admin") else ""
            self.tree.insert("", "end", iid=u["id"], values=(
                u["id"], u["username"],
                u.get("full_name", ""),
                u.get("email", ""),
                u.get("phone", ""),
                "🛡 Admin" if u.get("is_admin") else "Customer",
                u.get("created_at", "")[:10],
            ), tags=(tag,) if tag else ())
        self.count_lbl.config(text=f"{len(users)} users")

    def _apply_search(self):
        q = self.search_var.get().lower()
        if not q:
            self._populate(self.users)
            return
        filtered = [u for u in self.users
                    if q in u.get("username", "").lower()
                    or q in (u.get("full_name") or "").lower()
                    or q in (u.get("email") or "").lower()]
        self._populate(filtered)


# ─────────────────────────────────────────────────────────────────────────────
# Categories Tab
# ─────────────────────────────────────────────────────────────────────────────
class CategoriesTab(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_MAIN)
        self.user       = user
        self.categories = []
        self._build()

    def _build(self):
        # Top: table
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_MD, pady=(PAD_MD, PAD_MD))

        cols   = ("ID", "Name", "Description", "Created")
        widths = (60, 160, 320, 150)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Bottom: add form + delete button
        bottom = make_card(self)
        bottom.pack(fill="x", padx=PAD_MD, pady=(0, PAD_MD))
        bf = tk.Frame(bottom, bg=BG_CARD, padx=PAD_MD, pady=PAD_MD)
        bf.pack(fill="x")

        tk.Label(bf, text="Add New Category", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        row1 = tk.Frame(bf, bg=BG_CARD)
        row1.pack(fill="x")
        tk.Label(row1, text="Name *:", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD).pack(side="left")
        self.new_name = make_entry(row1, width=22)
        self.new_name.pack(side="left", ipady=5, padx=(6, 16))

        tk.Label(row1, text="Description:", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD).pack(side="left")
        self.new_desc = make_entry(row1, width=32)
        self.new_desc.pack(side="left", ipady=5, padx=(6, 16))

        make_button(row1, "➕  Add", self._add,
                    bg=SUCCESS, padx=14, pady=6).pack(side="left", padx=(0, 8))
        make_button(row1, "🗑  Delete Selected", self._delete,
                    bg=DANGER, padx=12, pady=6).pack(side="left")
        make_button(row1, "↻", self._load,
                    bg=BG_MAIN, fg=TEXT_MUTED, padx=8, pady=6).pack(side="right")

    def _load(self):
        try:
            self.categories = api.get_categories()
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for c in self.categories:
            self.tree.insert("", "end", iid=c["id"], values=(
                c["id"], c["name"],
                c.get("description", ""),
                c.get("created_at", "")[:16],
            ))

    def _add(self):
        name = self.new_name.get().strip()
        desc = self.new_desc.get().strip()
        if not name:
            messagebox.showwarning("Required", "Category name is required.")
            return
        try:
            api.create_category(name, desc or None)
            self.new_name.delete(0, "end")
            self.new_desc.delete(0, "end")
            self._load()
            messagebox.showinfo("Added ✅", f"Category '{name}' created!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a category to delete.")
            return
        cid = int(sel[0])
        cat = next((c for c in self.categories if c["id"] == cid), None)
        name = cat["name"] if cat else str(cid)
        if messagebox.askyesno("Delete Category",
                               f"Delete '{name}'?\n\nWarning: products in this "
                               "category may be affected."):
            try:
                api.delete_category(cid)
                self._load()
                messagebox.showinfo("Deleted", f"Category '{name}' deleted.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
