"""
Products Page — browse, search, filter, add to cart/wishlist, review
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class ProductsPage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user       = user
        self.navigate   = navigate
        self.products   = []
        self.categories = []
        self._build()
        self.after(80, self._load_categories)

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text="🛋️  Products", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        make_button(hdr, "↻  Refresh", self._load_products,
                    bg=BG_CARD, fg=TEXT_MUTED, pady=6, padx=12).pack(side="right")

        # ── Filter bar ──
        fcard = make_card(self)
        fcard.pack(fill="x", padx=PAD_XL, pady=(0, PAD_MD))
        frow = tk.Frame(fcard, bg=BG_CARD, padx=PAD_MD, pady=10)
        frow.pack(fill="x")

        def lbl(text):
            tk.Label(frow, text=text, font=FONT_H3,
                     fg=TEXT_MUTED, bg=BG_CARD).pack(side="left", padx=(10, 3))

        lbl("🔍 Search:")
        self.search_var = tk.StringVar()
        se = make_entry(frow, width=20)
        se.config(textvariable=self.search_var)
        se.pack(side="left", ipady=5, padx=(0, 10))
        self.search_var.trace_add("write", lambda *_: self.after(300, self._load_products))

        lbl("Category:")
        self.cat_var   = tk.StringVar(value="All")
        self.cat_combo = ttk.Combobox(frow, textvariable=self.cat_var,
                                      width=16, state="readonly", font=FONT_BODY)
        self.cat_combo.pack(side="left", ipady=4, padx=(0, 10))
        self.cat_combo.bind("<<ComboboxSelected>>", lambda _: self._load_products())

        lbl("Price ₹:")
        self.min_price = make_entry(frow, width=8)
        self.min_price.pack(side="left", ipady=5)
        tk.Label(frow, text="–", font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(side="left", padx=2)
        self.max_price = make_entry(frow, width=8)
        self.max_price.pack(side="left", ipady=5, padx=(0, 10))

        self.stock_var = tk.BooleanVar()
        tk.Checkbutton(frow, text="In Stock Only", variable=self.stock_var,
                       bg=BG_CARD, font=FONT_BODY, fg=TEXT_PRIMARY, cursor="hand2",
                       command=self._load_products).pack(side="left", padx=(0, 10))

        make_button(frow, "Apply", self._load_products,
                    bg=PRIMARY, padx=14, pady=5).pack(side="left")
        make_button(frow, "Clear", self._clear_filters,
                    bg=TEXT_MUTED, padx=10, pady=5).pack(side="left", padx=(6, 0))

        # ── Count label ──
        self.count_lbl = tk.Label(self, text="", font=FONT_SMALL,
                                   fg=TEXT_MUTED, bg=BG_MAIN)
        self.count_lbl.pack(anchor="w", padx=PAD_XL, pady=(0, 4))

        # ── Products table ──
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, 0))

        cols    = ("ID", "Product Name", "Category", "Price (₹)", "Stock", "Status")
        widths  = (50, 240, 120, 100, 70, 100)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _: self._view_details())
        self.tree.tag_configure("outstock", foreground=TEXT_MUTED)
        self.tree.tag_configure("lowstock", foreground=WARNING)

        # ── Action bar ──
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_XL, pady=(6, PAD_LG))
        make_button(abar, "🛒  Add to Cart",   self._add_cart).pack(side="left", padx=(0, 8))
        make_button(abar, "❤️  Add to Wishlist", self._add_wish,
                    bg=DANGER).pack(side="left", padx=(0, 8))
        make_button(abar, "🔍  View Details",  self._view_details,
                    bg=INFO).pack(side="left", padx=(0, 8))
        make_button(abar, "⭐  Write Review",  self._quick_review,
                    bg=ACCENT, fg=PRIMARY).pack(side="left")
        tk.Label(abar, text="  Double-click row for full details",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_MAIN).pack(side="right")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _load_categories(self):
        try:
            self.categories = api.get_categories()
            names = ["All"] + [c["name"] for c in self.categories]
            self.cat_combo["values"] = names
            self.cat_combo.set("All")
        except Exception:
            pass
        self._load_products()

    def _load_products(self, *_):
        search   = self.search_var.get().strip() or None
        cat_name = self.cat_var.get()
        cat_id   = next((c["id"] for c in self.categories
                         if c["name"] == cat_name), None)
        try:
            min_p = float(self.min_price.get()) if self.min_price.get().strip() else None
            max_p = float(self.max_price.get()) if self.max_price.get().strip() else None
        except ValueError:
            min_p = max_p = None
        in_stock = self.stock_var.get() or None

        try:
            self.products = api.get_products(
                category_id=cat_id, search=search,
                min_price=min_p, max_price=max_p, in_stock=in_stock)
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))
            return

        self.tree.delete(*self.tree.get_children())
        for p in self.products:
            stock = p["stock"]
            if stock == 0:
                status, tag = "❌ Out of Stock", "outstock"
            elif stock <= 5:
                status, tag = f"⚠  Low ({stock})", "lowstock"
            else:
                status, tag = f"✅ {stock} left", ""
            self.tree.insert("", "end", iid=p["id"], values=(
                p["id"], p["name"],
                p.get("category_name", "—"),
                f"{p['price']:,.0f}",
                stock, status,
            ), tags=(tag,) if tag else ())

        self.count_lbl.config(text=f"  {len(self.products)} products found")

    def _clear_filters(self):
        self.search_var.set("")
        self.cat_var.set("All")
        self.min_price.delete(0, "end")
        self.max_price.delete(0, "end")
        self.stock_var.set(False)
        self._load_products()

    def _sort(self, col):
        """Sort treeview by column."""
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            data.sort(key=lambda t: float(t[0].replace(",", "").replace("₹", "")))
        except ValueError:
            data.sort()
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a product first.")
            return None
        pid = int(sel[0])
        return next((p for p in self.products if p["id"] == pid), None)

    def _add_cart(self):
        p = self._selected()
        if not p: return
        if p["stock"] == 0:
            messagebox.showwarning("Out of Stock",
                                   f"'{p['name']}' is currently out of stock.")
            return
        qty = simpledialog.askinteger(
            "Quantity", f"How many '{p['name']}' to add?",
            minvalue=1, maxvalue=p["stock"], initialvalue=1, parent=self)
        if qty:
            try:
                api.add_to_cart(self.user["id"], p["id"], qty)
                messagebox.showinfo("Added ✅",
                                    f"{qty} × {p['name']} added to cart!\n"
                                    f"Subtotal: ₹{qty * p['price']:,.0f}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _add_wish(self):
        p = self._selected()
        if not p: return
        try:
            api.add_to_wishlist(self.user["id"], p["id"])
            messagebox.showinfo("Wishlist ❤️", f"'{p['name']}' saved to wishlist!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _view_details(self):
        p = self._selected()
        if p:
            ProductDetailDialog(self, p, self.user)

    def _quick_review(self):
        p = self._selected()
        if not p: return
        QuickReviewDialog(self, p, self.user)


# ── Product Detail Dialog ─────────────────────────────────────────────────────
class ProductDetailDialog(tk.Toplevel):
    def __init__(self, parent, product, user):
        super().__init__(parent)
        self.product = product
        self.user    = user
        self.title(f"{product['name']}")
        self.geometry("620x680")
        self.resizable(True, True)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()
        self.after(100, self._load_reviews)

    def _build(self):
        # Scrollable content
        container, inner = scrollable_frame(self)
        container.pack(fill="both", expand=True)

        p = self.product

        # Product info card
        card = make_card(inner)
        card.pack(fill="x", padx=PAD_LG, pady=PAD_LG)

        header = tk.Frame(card, bg=BG_CARD)
        header.pack(fill="x", padx=PAD_LG, pady=(PAD_LG, 0))

        tk.Label(header, text=p["name"], font=FONT_H1,
                 fg=TEXT_PRIMARY, bg=BG_CARD, wraplength=540,
                 justify="left").pack(anchor="w")

        cat = p.get("category_name", "")
        if cat:
            tk.Label(header, text=f"🗂  {cat}", font=FONT_SMALL,
                     fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=2)

        tk.Label(header, text=f"₹{p['price']:,.0f}",
                 font=("Helvetica", 28, "bold"),
                 fg=SECONDARY, bg=BG_CARD).pack(anchor="w", pady=(4, 0))

        # Stock badge
        if p["stock"] == 0:
            badge_bg, badge_txt = DANGER, "❌  Out of Stock"
        elif p["stock"] <= 5:
            badge_bg, badge_txt = WARNING, f"⚠  Only {p['stock']} left!"
        else:
            badge_bg, badge_txt = SUCCESS, f"✅  In Stock ({p['stock']} available)"
        tk.Label(header, text=badge_txt, font=FONT_H3,
                 fg=TEXT_LIGHT, bg=badge_bg,
                 padx=10, pady=4).pack(anchor="w", pady=6)

        # Description
        desc = p.get("description") or "No description provided."
        tk.Label(card, text=desc, font=FONT_BODY, fg=TEXT_MUTED,
                 bg=BG_CARD, wraplength=560, justify="left",
                 padx=PAD_LG, pady=(0, PAD_LG)).pack(anchor="w")

        # Action buttons
        btns = tk.Frame(inner, bg=BG_MAIN)
        btns.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))
        if p["stock"] > 0:
            make_button(btns, "🛒  Add to Cart",   self._add_cart,
                        bg=SECONDARY, padx=18, pady=9).pack(side="left", padx=(0, 8))
        make_button(btns, "❤️  Save to Wishlist", self._add_wish,
                    bg=DANGER, padx=18, pady=9).pack(side="left")

        # ── Reviews section ──
        tk.Label(inner, text="Customer Reviews", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w",
                                                    padx=PAD_LG, pady=(PAD_MD, 4))
        self.rev_frame = make_card(inner)
        self.rev_frame.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))

        # Write review
        rev_form = make_card(inner)
        rev_form.pack(fill="x", padx=PAD_LG, pady=(0, PAD_LG))
        fi = tk.Frame(rev_form, bg=BG_CARD, padx=PAD_LG, pady=PAD_MD)
        fi.pack(fill="x")
        tk.Label(fi, text="Write a Review", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        rrow = tk.Frame(fi, bg=BG_CARD)
        rrow.pack(anchor="w")
        tk.Label(rrow, text="Rating:", font=FONT_H3,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
        self.rating_var = tk.IntVar(value=5)
        for i in range(1, 6):
            tk.Radiobutton(rrow, text=f"{'⭐' * i}",
                           variable=self.rating_var, value=i,
                           bg=BG_CARD, font=FONT_SMALL, cursor="hand2").pack(side="left", padx=2)

        tk.Label(fi, text="Comment:", font=FONT_H3,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(8, 2))
        self.comment_box = tk.Text(fi, height=3, font=FONT_BODY,
                                   bg=BG_MAIN, relief="solid", bd=1,
                                   highlightthickness=1,
                                   highlightbackground=BORDER)
        self.comment_box.pack(fill="x", pady=(0, 8))
        make_button(fi, "⭐  Submit Review", self._submit_review,
                    bg=ACCENT, fg=PRIMARY).pack(anchor="w")

    def _load_reviews(self):
        for w in self.rev_frame.winfo_children():
            w.destroy()

        try:
            data    = api.get_reviews(self.product["id"])
            reviews = data.get("reviews", [])
            avg     = data.get("average_rating", 0)
            count   = data.get("count", 0)
        except Exception:
            tk.Label(self.rev_frame, text="Could not load reviews.",
                     font=FONT_BODY, fg=DANGER, bg=BG_CARD).pack(pady=8)
            return

        # Summary bar
        summ = tk.Frame(self.rev_frame, bg=BG_CARD)
        summ.pack(fill="x", padx=PAD_MD, pady=(PAD_MD, 4))
        stars = "⭐" * round(avg) if avg else "☆☆☆☆☆"
        tk.Label(summ, text=f"{stars}  {avg:.1f} / 5.0  ({count} reviews)",
                 font=FONT_H2, fg=ACCENT, bg=BG_CARD).pack(side="left")

        if not reviews:
            tk.Label(self.rev_frame, text="No reviews yet — be the first!",
                     font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD,
                     pady=12).pack()
            return

        for r in reviews[:8]:
            rc = tk.Frame(self.rev_frame, bg="#F9F9F5",
                          highlightthickness=1, highlightbackground=BORDER)
            rc.pack(fill="x", padx=PAD_MD, pady=3)

            top = tk.Frame(rc, bg="#F9F9F5")
            top.pack(fill="x", padx=8, pady=(6, 2))
            tk.Label(top, text="⭐" * r["rating"],
                     font=FONT_BODY, fg=ACCENT, bg="#F9F9F5").pack(side="left")
            uname = r.get("full_name") or r.get("username", "User")
            tk.Label(top, text=f"  {uname}",
                     font=FONT_H3, fg=TEXT_PRIMARY, bg="#F9F9F5").pack(side="left")
            tk.Label(top, text=r.get("created_at", "")[:10],
                     font=FONT_SMALL, fg=TEXT_MUTED, bg="#F9F9F5").pack(side="right")
            if r.get("comment"):
                tk.Label(rc, text=r["comment"], font=FONT_BODY,
                         fg=TEXT_MUTED, bg="#F9F9F5", wraplength=520,
                         justify="left", padx=8, pady=(0, 6)).pack(anchor="w")

    def _add_cart(self):
        qty = simpledialog.askinteger(
            "Quantity", f"How many '{self.product['name']}' to add?",
            minvalue=1, maxvalue=self.product["stock"],
            initialvalue=1, parent=self)
        if qty:
            try:
                api.add_to_cart(self.user["id"], self.product["id"], qty)
                messagebox.showinfo("Added ✅",
                    f"{qty} × {self.product['name']} added to cart!", parent=self)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=self)

    def _add_wish(self):
        try:
            api.add_to_wishlist(self.user["id"], self.product["id"])
            messagebox.showinfo("Wishlist ❤️",
                                f"'{self.product['name']}' saved!", parent=self)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)

    def _submit_review(self):
        comment = self.comment_box.get("1.0", "end").strip()
        try:
            api.add_review(self.product["id"], self.user["id"],
                           self.rating_var.get(), comment or None)
            messagebox.showinfo("Thank You! ⭐",
                                "Your review has been submitted.", parent=self)
            self.comment_box.delete("1.0", "end")
            self._load_reviews()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)


# ── Quick Review Dialog ───────────────────────────────────────────────────────
class QuickReviewDialog(tk.Toplevel):
    def __init__(self, parent, product, user):
        super().__init__(parent)
        self.product = product
        self.user    = user
        self.title(f"Review — {product['name']}")
        self.geometry("400x280")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()

    def _build(self):
        tk.Label(self, text=f"⭐  Review: {self.product['name']}",
                 font=FONT_H2, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            padx=PAD_LG, pady=(PAD_LG, PAD_MD), anchor="w")

        card = make_card(self)
        card.pack(fill="x", padx=PAD_LG)
        fi = tk.Frame(card, bg=BG_CARD, padx=PAD_MD, pady=PAD_MD)
        fi.pack(fill="x")

        rrow = tk.Frame(fi, bg=BG_CARD)
        rrow.pack(anchor="w")
        tk.Label(rrow, text="Rating:", font=FONT_H3,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
        self.rating_var = tk.IntVar(value=5)
        for i in range(1, 6):
            tk.Radiobutton(rrow, text=str(i), variable=self.rating_var,
                           value=i, bg=BG_CARD, font=FONT_BODY,
                           cursor="hand2").pack(side="left", padx=4)

        tk.Label(fi, text="Comment (optional):", font=FONT_H3,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(10, 2))
        self.comment = tk.Text(fi, height=3, font=FONT_BODY,
                               bg=BG_MAIN, relief="solid", bd=1)
        self.comment.pack(fill="x")

        btns = tk.Frame(self, bg=BG_MAIN)
        btns.pack(fill="x", padx=PAD_LG, pady=PAD_MD)
        make_button(btns, "Submit", self._submit, bg=SUCCESS).pack(side="left", padx=(0, 8))
        make_button(btns, "Cancel", self.destroy, bg=TEXT_MUTED).pack(side="left")

    def _submit(self):
        comment = self.comment.get("1.0", "end").strip()
        try:
            api.add_review(self.product["id"], self.user["id"],
                           self.rating_var.get(), comment or None)
            messagebox.showinfo("Thanks!", "Review submitted!", parent=self)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self)
