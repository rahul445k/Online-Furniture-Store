"""
Wishlist Page — saved products, move to cart
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class WishlistPage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user     = user
        self.navigate = navigate
        self.items    = []
        self._build()
        self.after(80, self._load)

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text="❤️  Wishlist", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        make_button(hdr, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, pady=6, padx=12).pack(side="right")
        make_button(hdr, "🛋️  Shop More",
                    lambda: self.navigate("products"),
                    bg=SECONDARY, pady=6, padx=12).pack(side="right", padx=(0, 8))

        # Empty state label
        self.empty_lbl = tk.Label(self,
            text="Your wishlist is empty.\nBrowse products and click ❤️ to save them!",
            font=FONT_H2, fg=TEXT_MUTED, bg=BG_MAIN, justify="center")

        # Table
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_MD))

        cols   = ("ID", "Product Name", "Price (₹)", "Stock", "Added On")
        widths = (60, 270, 120, 120, 160)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        self.tree.column("Price (₹)", anchor="center")
        self.tree.column("Stock",     anchor="center")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=2, pady=2)
        self.tree.tag_configure("outstock", foreground=TEXT_MUTED)
        self.tree.tag_configure("lowstock", foreground=WARNING)

        # Action bar
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))
        make_button(abar, "🛒  Move to Cart",    self._to_cart,
                    bg=SECONDARY).pack(side="left", padx=(0, 8))
        make_button(abar, "🗑  Remove",           self._remove,
                    bg=DANGER).pack(side="left", padx=(0, 8))
        make_button(abar, "🧹  Clear Wishlist",  self._clear_all,
                    bg=TEXT_MUTED).pack(side="left")
        self.count_lbl = tk.Label(abar, text="", font=FONT_SMALL,
                                   fg=TEXT_MUTED, bg=BG_MAIN)
        self.count_lbl.pack(side="right")

    def _load(self):
        try:
            self.items = api.get_wishlist(self.user["id"])
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        self.tree.delete(*self.tree.get_children())
        for it in self.items:
            stock = it["stock"]
            if stock == 0:
                stock_txt, tag = "❌ Out of Stock", "outstock"
            elif stock <= 5:
                stock_txt, tag = f"⚠  Only {stock} left", "lowstock"
            else:
                stock_txt, tag = f"✅ {stock} in stock", ""
            self.tree.insert("", "end", iid=it["id"], values=(
                it["id"],
                it["name"],
                f"{it['price']:,.0f}",
                stock_txt,
                it.get("added_at", "")[:16],
            ), tags=(tag,) if tag else ())

        count = len(self.items)
        self.count_lbl.config(text=f"{count} saved item{'s' if count != 1 else ''}")

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an item first.")
            return None
        wid = int(sel[0])
        return next((i for i in self.items if i["id"] == wid), None)

    def _to_cart(self):
        item = self._selected()
        if not item: return
        if item["stock"] == 0:
            messagebox.showwarning("Out of Stock",
                                   f"'{item['name']}' is currently out of stock.")
            return
        qty = simpledialog.askinteger(
            "Quantity",
            f"How many '{item['name']}' to add to cart?",
            minvalue=1, maxvalue=item["stock"], initialvalue=1, parent=self)
        if qty:
            try:
                api.add_to_cart(self.user["id"], item["product_id"], qty)
                messagebox.showinfo("Added ✅",
                    f"{qty} × {item['name']} added to cart!")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _remove(self):
        item = self._selected()
        if not item: return
        if messagebox.askyesno("Remove",
                               f"Remove '{item['name']}' from your wishlist?"):
            try:
                api.remove_from_wishlist(item["id"])
                self._load()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _clear_all(self):
        if not self.items:
            messagebox.showinfo("Empty", "Wishlist is already empty.")
            return
        if messagebox.askyesno("Clear Wishlist",
                               "Remove ALL items from your wishlist?"):
            try:
                for item in self.items:
                    api.remove_from_wishlist(item["id"])
                self._load()
            except Exception as e:
                messagebox.showerror("Error", str(e))
