"""
Orders Page — view order history, track status, view order details
"""
import tkinter as tk
from tkinter import ttk, messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


STATUS_COLORS = {
    "Pending":    WARNING,
    "Processing": INFO,
    "Shipped":    SECONDARY,
    "Delivered":  SUCCESS,
    "Cancelled":  DANGER,
}

STATUS_ICONS = {
    "Pending":    "⏳",
    "Processing": "⚙️",
    "Shipped":    "🚚",
    "Delivered":  "✅",
    "Cancelled":  "❌",
}


class OrdersPage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user     = user
        self.navigate = navigate
        self.orders   = []
        self._build()
        self.after(80, self._load)

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = tk.Frame(self, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_XL, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text="📦  My Orders", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        make_button(hdr, "↻  Refresh", self._load,
                    bg=BG_CARD, fg=TEXT_MUTED, pady=6, padx=12).pack(side="right")
        make_button(hdr, "🛋️  Shop More",
                    lambda: self.navigate("products"),
                    bg=SECONDARY, pady=6, padx=12).pack(side="right", padx=(0, 8))

        # Status filter tabs
        fbar = tk.Frame(self, bg=BG_MAIN)
        fbar.pack(fill="x", padx=PAD_XL, pady=(0, PAD_MD))
        tk.Label(fbar, text="Filter:", font=FONT_H3,
                 fg=TEXT_MUTED, bg=BG_MAIN).pack(side="left", padx=(0, 8))
        self.filter_var = tk.StringVar(value="All")
        for label in ["All", "Pending", "Processing", "Shipped", "Delivered", "Cancelled"]:
            color = STATUS_COLORS.get(label, PRIMARY)
            btn = tk.Button(fbar, text=label, font=FONT_SMALL,
                            bg=BG_CARD, fg=color if label != "All" else TEXT_PRIMARY,
                            relief="flat", cursor="hand2", padx=10, pady=4,
                            command=lambda s=label: self._filter(s))
            btn.pack(side="left", padx=2)

        # ── Table ──
        tbl = make_card(self)
        tbl.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_MD))

        cols   = ("Order #", "Date", "Total (₹)", "Status", "Items", "Address")
        widths = (80, 150, 110, 120, 50, 230)
        self.tree = ttk.Treeview(tbl, columns=cols, show="headings",
                                  selectmode="browse")
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, minwidth=40, anchor="w")
        self.tree.column("Order #",    anchor="center")
        self.tree.column("Total (₹)", anchor="center")
        self.tree.column("Items",      anchor="center")

        sb = ttk.Scrollbar(tbl, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=2, pady=2)
        self.tree.bind("<Double-1>", lambda _: self._view_details())
        for status, color in STATUS_COLORS.items():
            self.tree.tag_configure(status, foreground=color)

        # Action bar
        abar = tk.Frame(self, bg=BG_MAIN)
        abar.pack(fill="x", padx=PAD_XL, pady=(0, PAD_LG))
        make_button(abar, "🔍  View Details", self._view_details,
                    bg=INFO).pack(side="left", padx=(0, 8))
        tk.Label(abar, text="  Double-click an order to view full details",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_MAIN).pack(side="right")
        self.count_lbl = tk.Label(abar, text="", font=FONT_SMALL,
                                   fg=TEXT_MUTED, bg=BG_MAIN)
        self.count_lbl.pack(side="left")

    # ── Data ──────────────────────────────────────────────────────────────────
    def _load(self):
        try:
            self.orders = api.get_user_orders(self.user["id"])
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._populate(self.orders)

    def _filter(self, status):
        self.filter_var.set(status)
        if status == "All":
            self._populate(self.orders)
        else:
            self._populate([o for o in self.orders if o.get("status") == status])

    def _populate(self, orders):
        self.tree.delete(*self.tree.get_children())
        for o in orders:
            status = o.get("status", "Pending")
            icon   = STATUS_ICONS.get(status, "")
            self.tree.insert("", "end", iid=o["id"], values=(
                f"#{o['id']}",
                o.get("created_at", "")[:16],
                f"{o['total_amount']:,.0f}",
                f"{icon} {status}",
                "—",
                (o.get("shipping_address") or "")[:50],
            ), tags=(status,))
        self.count_lbl.config(text=f"{len(orders)} orders")

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an order first.")
            return None
        return int(sel[0])

    def _view_details(self):
        oid = self._selected_id()
        if not oid: return
        try:
            order = api.get_order(oid)
            OrderDetailDialog(self, order)
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ── Order Detail Dialog ───────────────────────────────────────────────────────
class OrderDetailDialog(tk.Toplevel):
    def __init__(self, parent, order):
        super().__init__(parent)
        self.order = order
        self.title(f"Order #{order['id']} — Details")
        self.geometry("560x560")
        self.resizable(True, True)
        self.configure(bg=BG_MAIN)
        self.grab_set()
        self._build()

    def _build(self):
        o = self.order

        container, inner = scrollable_frame(self)
        container.pack(fill="both", expand=True)

        # Header
        hdr = tk.Frame(inner, bg=BG_MAIN)
        hdr.pack(fill="x", padx=PAD_LG, pady=(PAD_LG, PAD_MD))
        tk.Label(hdr, text=f"Order #{o['id']}",
                 font=FONT_H1, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(side="left")
        status = o.get("status", "")
        icon   = STATUS_ICONS.get(status, "")
        color  = STATUS_COLORS.get(status, TEXT_MUTED)
        tk.Label(hdr, text=f"{icon} {status}",
                 font=FONT_H2, fg=color, bg=BG_MAIN).pack(side="right")

        # Order info card
        info_card = make_card(inner)
        info_card.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))
        ic = tk.Frame(info_card, bg=BG_CARD, padx=PAD_LG, pady=PAD_MD)
        ic.pack(fill="x")

        def info_row(label, value, value_color=TEXT_PRIMARY):
            r = tk.Frame(ic, bg=BG_CARD)
            r.pack(fill="x", pady=3)
            tk.Label(r, text=label, font=FONT_H3, fg=TEXT_MUTED,
                     bg=BG_CARD, width=16, anchor="w").pack(side="left")
            tk.Label(r, text=value, font=FONT_BODY, fg=value_color,
                     bg=BG_CARD, wraplength=360, justify="left").pack(side="left")

        info_row("Date:",          o.get("created_at", "")[:16])
        info_row("Total:",         f"₹{o['total_amount']:,.0f}", SECONDARY)
        info_row("Ship To:",       o.get("shipping_address", "—"))
        if o.get("notes"):
            info_row("Notes:",     o["notes"])

        # Status timeline
        tl_card = make_card(inner)
        tl_card.pack(fill="x", padx=PAD_LG, pady=(0, PAD_MD))
        tl = tk.Frame(tl_card, bg=BG_CARD, padx=PAD_LG, pady=PAD_MD)
        tl.pack(fill="x")
        tk.Label(tl, text="Order Status Timeline",
                 font=FONT_H2, fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        statuses  = ["Pending", "Processing", "Shipped", "Delivered"]
        current   = o.get("status", "Pending")
        current_i = statuses.index(current) if current in statuses else -1
        tl_row    = tk.Frame(tl, bg=BG_CARD)
        tl_row.pack(fill="x")

        for i, st in enumerate(statuses):
            done   = i <= current_i
            circle_bg = STATUS_COLORS.get(st, TEXT_MUTED) if done else BG_MAIN
            circle_fg = TEXT_LIGHT if done else TEXT_MUTED
            col    = tk.Frame(tl_row, bg=BG_CARD)
            col.pack(side="left", expand=True)
            tk.Label(col, text=STATUS_ICONS.get(st, "●"),
                     font=("Helvetica", 16),
                     fg=circle_fg if not done else STATUS_COLORS.get(st, TEXT_MUTED),
                     bg=BG_CARD).pack()
            tk.Label(col, text=st, font=FONT_SMALL,
                     fg=STATUS_COLORS.get(st) if done else TEXT_MUTED,
                     bg=BG_CARD).pack()
            if i < len(statuses) - 1:
                sep_color = SUCCESS if i < current_i else BORDER
                tk.Frame(tl_row, bg=sep_color, height=2,
                         width=40).pack(side="left", pady=8)

        # Items table
        tk.Label(inner, text="Items Ordered",
                 font=FONT_H2, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            anchor="w", padx=PAD_LG, pady=(PAD_MD, 4))
        items_card = make_card(inner)
        items_card.pack(fill="x", padx=PAD_LG, pady=(0, PAD_LG))
        ic2 = tk.Frame(items_card, bg=BG_CARD, padx=PAD_LG, pady=PAD_MD)
        ic2.pack(fill="x")

        total_check = 0
        for item in o.get("items", []):
            subtotal = item["quantity"] * item["unit_price"]
            total_check += subtotal
            row = tk.Frame(ic2, bg=BG_CARD)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=f"• {item['product_name']}",
                     font=FONT_BODY, fg=TEXT_PRIMARY, bg=BG_CARD,
                     anchor="w").pack(side="left")
            tk.Label(row,
                     text=f"×{item['quantity']}  @  ₹{item['unit_price']:,.0f}"
                          f"  =  ₹{subtotal:,.0f}",
                     font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(side="right")

        tk.Frame(ic2, bg=BORDER, height=1).pack(fill="x", pady=6)
        tr = tk.Frame(ic2, bg=BG_CARD)
        tr.pack(fill="x")
        tk.Label(tr, text="TOTAL", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(side="left")
        tk.Label(tr, text=f"₹{o['total_amount']:,.0f}",
                 font=("Helvetica", 18, "bold"),
                 fg=SECONDARY, bg=BG_CARD).pack(side="right")
