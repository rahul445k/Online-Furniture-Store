"""
Profile Page — view & update user profile, account stats
"""
import tkinter as tk
from tkinter import messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from gui.theme import *
import gui.api_client as api


class ProfilePage(tk.Frame):
    def __init__(self, parent, user, navigate):
        super().__init__(parent, bg=BG_MAIN)
        self.user     = user
        self.navigate = navigate
        self._build()
        self.after(100, self._load_stats)

    def _build(self):
        tk.Label(self, text="👤  My Profile", font=FONT_TITLE,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(
            anchor="w", padx=PAD_XL, pady=(PAD_LG, PAD_MD))

        # Two-column layout
        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=PAD_XL, pady=(0, PAD_LG))

        left  = tk.Frame(body, bg=BG_MAIN)
        left.pack(side="left", fill="both", expand=True, padx=(0, PAD_MD))
        right = tk.Frame(body, bg=BG_MAIN, width=280)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        # ── Left: editable form ──
        form_card = make_card(left)
        form_card.pack(fill="x", pady=(0, PAD_MD))
        fi = tk.Frame(form_card, bg=BG_CARD, padx=PAD_LG, pady=PAD_LG)
        fi.pack(fill="x")

        # Avatar
        av = tk.Frame(fi, bg=BG_CARD)
        av.pack(fill="x", pady=(0, PAD_MD))
        tk.Label(av, text="👤", font=("Helvetica", 52),
                 fg=PRIMARY, bg=BG_CARD).pack(side="left")
        name_info = tk.Frame(av, bg=BG_CARD)
        name_info.pack(side="left", padx=PAD_MD)
        full_name = self.user.get("full_name") or self.user.get("username", "")
        role      = "🛡  Administrator" if self.user.get("is_admin") else "🛒  Customer"
        since     = self.user.get("created_at", "")[:10]
        tk.Label(name_info, text=full_name, font=FONT_H1,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w")
        tk.Label(name_info, text=f"@{self.user.get('username','')}",
                 font=FONT_BODY, fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")
        tk.Label(name_info, text=role, font=FONT_H3,
                 fg=SECONDARY, bg=BG_CARD).pack(anchor="w")
        tk.Label(name_info, text=f"Member since {since}",
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

        tk.Frame(fi, bg=BORDER, height=1).pack(fill="x", pady=PAD_MD)

        tk.Label(fi, text="Edit Profile", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, PAD_MD))

        def row(label, key):
            r = tk.Frame(fi, bg=BG_CARD)
            r.pack(fill="x", pady=5)
            tk.Label(r, text=label, font=FONT_H3, fg=TEXT_MUTED,
                     bg=BG_CARD, width=16, anchor="w").pack(side="left")
            e = make_entry(r, width=32)
            e.insert(0, self.user.get(key) or "")
            e.pack(side="left", ipady=6, fill="x", expand=True)
            return e

        self.e_fname = row("Full Name", "full_name")
        self.e_email = row("Email",     "email")
        self.e_phone = row("Phone",     "phone")

        tk.Label(fi, text="Address", font=FONT_H3, fg=TEXT_MUTED,
                 bg=BG_CARD).pack(anchor="w", pady=(8, 2))
        self.e_addr = tk.Text(fi, height=3, font=FONT_BODY,
                              bg=BG_MAIN, relief="solid", bd=1,
                              highlightthickness=1, highlightbackground=BORDER)
        saved_addr = self.user.get("address") or ""
        self.e_addr.insert("1.0", saved_addr)
        self.e_addr.pack(fill="x", pady=(0, PAD_MD))

        btns = tk.Frame(fi, bg=BG_CARD)
        btns.pack(fill="x")
        make_button(btns, "💾  Save Changes", self._save,
                    bg=SUCCESS, padx=18, pady=8).pack(side="left", padx=(0, 8))
        make_button(btns, "↺  Reset", self._reset,
                    bg=TEXT_MUTED, padx=12, pady=8).pack(side="left")

        # ── Right: account info + quick stats ──
        # Account info
        acc_card = make_card(right)
        acc_card.pack(fill="x", pady=(0, PAD_MD))
        ac = tk.Frame(acc_card, bg=BG_CARD, padx=PAD_MD, pady=PAD_MD)
        ac.pack(fill="x")
        tk.Label(ac, text="Account Info", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        def info_row(label, val):
            r = tk.Frame(ac, bg=BG_CARD)
            r.pack(fill="x", pady=4)
            tk.Frame(r, bg=BORDER, width=1).pack(side="left", fill="y", padx=(0, 8))
            tk.Label(r, text=label, font=FONT_SMALL, fg=TEXT_MUTED,
                     bg=BG_CARD, anchor="w").pack(anchor="w")
            tk.Label(r, text=val, font=FONT_H3, fg=TEXT_PRIMARY,
                     bg=BG_CARD, anchor="w").pack(anchor="w")

        info_row("User ID",   f"#{self.user.get('id','')} ")
        info_row("Username",  self.user.get("username", ""))
        info_row("Role",      "Administrator" if self.user.get("is_admin") else "Customer")
        info_row("Joined",    self.user.get("created_at", "")[:10])

        # Quick stats
        stats_card = make_card(right)
        stats_card.pack(fill="x")
        sc = tk.Frame(stats_card, bg=BG_CARD, padx=PAD_MD, pady=PAD_MD)
        sc.pack(fill="x")
        tk.Label(sc, text="My Activity", font=FONT_H2,
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack(anchor="w", pady=(0, 8))
        self.stat_labels = {}
        for key, label in [("orders", "Total Orders"),
                            ("wishlist", "Wishlist Items"),
                            ("reviews", "Reviews Given")]:
            r = tk.Frame(sc, bg=BG_CARD)
            r.pack(fill="x", pady=4)
            tk.Label(r, text=label, font=FONT_BODY, fg=TEXT_MUTED,
                     bg=BG_CARD).pack(side="left")
            lbl = tk.Label(r, text="…", font=FONT_H3,
                           fg=PRIMARY, bg=BG_CARD)
            lbl.pack(side="right")
            self.stat_labels[key] = lbl

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _load_stats(self):
        uid = self.user["id"]
        try:
            orders   = api.get_user_orders(uid)
            wishlist = api.get_wishlist(uid)
            self.stat_labels["orders"].config(text=str(len(orders)))
            self.stat_labels["wishlist"].config(text=str(len(wishlist)))
            self.stat_labels["reviews"].config(text="—")
        except Exception:
            pass

    def _save(self):
        data = {}
        fname = self.e_fname.get().strip()
        email = self.e_email.get().strip()
        phone = self.e_phone.get().strip()
        addr  = self.e_addr.get("1.0", "end").strip()

        if fname: data["full_name"] = fname
        if email: data["email"]     = email
        if phone: data["phone"]     = phone
        if addr:  data["address"]   = addr

        if not data:
            messagebox.showinfo("Nothing to save", "Make changes first.")
            return
        try:
            api.update_user(self.user["id"], data)
            self.user.update(data)
            messagebox.showinfo("Saved ✅", "Profile updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _reset(self):
        self.e_fname.delete(0, "end")
        self.e_fname.insert(0, self.user.get("full_name") or "")
        self.e_email.delete(0, "end")
        self.e_email.insert(0, self.user.get("email") or "")
        self.e_phone.delete(0, "end")
        self.e_phone.insert(0, self.user.get("phone") or "")
        self.e_addr.delete("1.0", "end")
        self.e_addr.insert("1.0", self.user.get("address") or "")
