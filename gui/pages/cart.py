"""
Cart Page — view cart, adjust quantities, checkout
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class CartPage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user      = user
        self.navigate  = navigate
        self.cart_data = {"items": [], "total": 0, "count": 0}
        self._build()
        self.after(80, self._load)

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text="🛒  Shopping Cart", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        make_button(hdr, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, pady=6, padx=12).pack(side="right")
        make_button(hdr, "🛋️  Continue Shopping",
                    lambda: self.navigate("products"),
                    bg=INFO, pady=6, padx=12).pack(side="right", padx=(0, 8))

        # ── Cart table ──
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_MD))

        cols   = ("Cart ID", "Product Name", "Unit Price", "Qty", "Subtotal")
        widths = (70, 280, 120, 70, 120)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="center")
        self.tree.column("Product Name", anchor="w")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=2, pady=2)

        # ── Bottom action bar ──
        bot = tk.Frame(self, bg=BG_MAIN)
        bot.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))

        left = tk.Frame(bot, bg=BG_MAIN)
        left.pack(side="left")
        make_button(left, "➕  +1",     self._qty_inc,
                    bg=SUCCESS, padx=10, pady=7).pack(side="left", padx=(0, 6))
        make_button(left, "➖  -1",     self._qty_dec,
                    bg=WARNING, padx=10, pady=7).pack(side="left", padx=(0, 6))
        make_button(left, "🗑  Remove",  self._remove,
                    bg=DANGER, padx=10, pady=7).pack(side="left", padx=(0, 6))
        make_button(left, "🧹  Clear Cart", self._clear,
                    bg=TEXT_MUTED, padx=10, pady=7).pack(side="left")

        right = tk.Frame(bot, bg=BG_MAIN)
        right.pack(side="right")
        self.total_lbl = tk.Label(right, text="Total: ₹0.00",
                                   font=("Helvetica", 20, "bold"),
                                   fg=SECONDARY, bg=BG_MAIN)
        self.total_lbl.pack(side="left", padx=(0, PAD_LG))
        make_button(right, "🏷  CHECKOUT →", self._checkout,
                    bg=SUCCESS, padx=24, pady=10).pack(side="left")

    # ── Data ──────────────────────────────────────────────────────────────────
    def _load(self):
        try:
            self.cart_data = api.get_cart(self.user["id"])
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        self.tree.delete(*self.tree.get_children())
        for item in self.cart_data["items"]:
            self.tree.insert("", "end", iid=item["id"], values=(
                item["id"],
                item["name"],
                f"₹{item['price']:,.0f}",
                item["quantity"],
                f"₹{item['subtotal']:,.0f}",
            ))

        total = self.cart_data.get("total", 0)
        count = self.cart_data.get("count", 0)
        self.total_lbl.config(
            text=f"Total: ₹{total:,.0f}  ({count} item{'s' if count != 1 else ''})")

    def _selected_item(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a cart item first.")
            return None
        cid = int(sel[0])
        return next((i for i in self.cart_data["items"] if i["id"] == cid), None)

    def _qty_inc(self):
        item = self._selected_item()
        if not item: return
        try:
            api.update_cart_item(item["id"], item["quantity"] + 1)
            self._load()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _qty_dec(self):
        item = self._selected_item()
        if not item: return
        new_qty = item["quantity"] - 1
        try:
            api.update_cart_item(item["id"], new_qty)
            self._load()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _remove(self):
        item = self._selected_item()
        if not item: return
        if messagebox.askyesno("Remove Item",
                               f"Remove '{item['name']}' from your cart?"):
            try:
                api.remove_from_cart(item["id"])
                self._load()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _clear(self):
        if not self.cart_data["items"]:
            messagebox.showinfo("Empty Cart", "Your cart is already empty.")
            return
        if messagebox.askyesno("Clear Cart",
                               "Remove ALL items from your cart?"):
            try:
                api.clear_cart(self.user["id"])
                self._load()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _checkout(self):
        if not self.cart_data["items"]:
            messagebox.showinfo("Empty Cart",
                                "Add some products to your cart first!")
            return
        CheckoutDialog(self, self.user, self.cart_data,
                       on_complete=lambda: (self._load(), self.navigate("orders")))


# ── Checkout Dialog ───────────────────────────────────────────────────────────
class CheckoutDialog(tk.Toplevel):
    def __init__(self, parent, user, cart_data, on_complete):
        super().__init__(parent)
        self.user        = user
        self.cart_data   = cart_data
        self.on_complete = on_complete
        self.title("Checkout — Confirm Order")
        self.geometry("520x520")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text="📋  Order Summary", font=FONT_H1,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            padx=PAD_LG, pady=(PAD_LG, PAD_MD), anchor="w")

        # Items card
        items_card = make_card(self)
        items_card.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))
        ic = tk.Frame(items_card, bg=BG_CARD, padx=PAD_MD, pady=PAD_MD)
        ic.pack(fill="x")

        for item in self.cart_data["items"]:
            row = tk.Frame(ic, bg=BG_CARD)
            row.pack(fill="x", pady=3)
            tk.Label(row,
                     text=f"• {item['name']}  ×{item['quantity']}",
                     font=FONT_BODY, fg=TEXT_PRIMARY, bg=BG_CARD,
                     anchor="w").pack(side="left")
            tk.Label(row,
                     text=f"₹{item['subtotal']:,.0f}",
                     font=FONT_H3, fg=SECONDARY, bg=BG_CARD).pack(side="right")

        tk.Frame(ic, bg=BORDER, height=1).pack(fill="x", pady=6)
        tr = tk.Frame(ic, bg=BG_CARD)
        tr.pack(fill="x")
        tk.Label(tr, text="TOTAL AMOUNT", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
        tk.Label(tr,
                 text=f"₹{self.cart_data['total']:,.0f}",
                 font=("Helvetica", 20, "bold"),
                 fg=SECONDARY, bg=BG_CARD).pack(side="right")

        # Address
        tk.Label(self, text="📍  Shipping Address  *",
                 font=FONT_H3, fg=TEXT_PRIMARY,
                 bg=BG_MAIN).pack(anchor="w", padx=PAD_LG, pady=(0, 4))
        self.addr_box = tk.Text(self, height=3, font=FONT_BODY,
                                bg=BG_CARD, relief="solid", bd=1,
                                highlightthickness=1, highlightbackground=BORDER)
        saved = self.user.get("address") or ""
        self.addr_box.insert("1.0", saved)
        self.addr_box.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))

        tk.Label(self, text="📝  Order Notes (optional)",
                 font=FONT_H3, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            anchor="w", padx=PAD_LG)
        self.notes_box = tk.Text(self, height=2, font=FONT_BODY,
                                 bg=BG_CARD, relief="solid", bd=1,
                                 highlightthickness=1, highlightbackground=BORDER)
        self.notes_box.pack(fill="x", padx=PAD_LG, pady=(4, PAD_MD))

        # Buttons
        btns = tk.Frame(self, bg=BG_MAIN)
        btns.pack(fill="x", padx=PAD_LG, pady=(0, PAD_LG))
        make_button(btns, "✅  Place Order", self._place_order,
                    bg=SUCCESS, padx=24, pady=10).pack(side="left", padx=(0, 8))
        make_button(btns, "❌  Cancel", self.destroy,
                    bg=TEXT_MUTED, padx=16, pady=10).pack(side="left")

    def _place_order(self):
        addr  = self.addr_box.get("1.0", "end").strip()
        notes = self.notes_box.get("1.0", "end").strip()
        if not addr:
            messagebox.showwarning("Address Required",
                                   "Please enter a delivery address.",
                                   parent=self)
            return
        try:
            result = api.create_order(self.user["id"], addr, notes or None)
            oid    = result.get("order_id")
            total  = result.get("total", 0)
            messagebox.showinfo(
                "🎉  Order Placed!",
                f"Order #{oid} has been placed successfully!\n\n"
                f"Total: ₹{total:,.0f}\n"
                f"We'll update you on the status shortly.",
                parent=self)
            self.destroy()
            if self.on_complete:
                self.on_complete()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
