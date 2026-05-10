"""
Login & Registration Window for Furniture Bazar
"""
import tkinter as tk
from tkinter import messagebox
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gui.theme import *
import gui.api_client as api


class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.root.title("Furniture Bazar — Login")
        self.root.geometry("900x580")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)
        self._center_window()
        apply_ttk_theme()
        self._build()

    def _center_window(self):
        self.root.update_idletasks()
        w, h = 900, 580
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build(self):
        # Left branding panel
        left = tk.Frame(self.root, bg=PRIMARY, width=400)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="🪑", font=("Helvetica", 64),
                 bg=PRIMARY, fg=SECONDARY).pack(pady=(80, 10))
        tk.Label(left, text="Furniture Bazar",
                 font=("Helvetica", 26, "bold"),
                 fg=TEXT_LIGHT, bg=PRIMARY).pack()
        tk.Label(left, text="Premium Furniture Store",
                 font=FONT_BODY, fg="#AAAAAA", bg=PRIMARY).pack(pady=4)

        tk.Frame(left, bg=SECONDARY, height=2, width=120).pack(pady=20)

        for feat in ["🛒  Shop & Browse Products",
                     "📦  Track Your Orders",
                     "❤️   Manage Wishlist",
                     "⭐  Write Reviews"]:
            tk.Label(left, text=feat, font=FONT_BODY,
                     fg="#CCCCCC", bg=PRIMARY, anchor="w").pack(
                pady=4, padx=40, fill="x")

        tk.Label(left, text="admin / admin123  |  demo / demo123",
                 font=FONT_SMALL, fg="#666666", bg=PRIMARY).pack(side="bottom", pady=20)

        # Right login panel
        right = tk.Frame(self.root, bg=BG_MAIN)
        right.pack(side="right", fill="both", expand=True)

        self.notebook_frame = tk.Frame(right, bg=BG_MAIN)
        self.notebook_frame.pack(fill="both", expand=True, padx=40, pady=40)

        # Tab buttons
        tab_bar = tk.Frame(self.notebook_frame, bg=BG_MAIN)
        tab_bar.pack(fill="x", pady=(0, 20))

        self.tab_var = tk.StringVar(value="login")
        self.btn_login_tab = tk.Button(
            tab_bar, text="LOGIN", font=FONT_BTN,
            bg=SECONDARY, fg=TEXT_LIGHT, relief="flat",
            padx=20, pady=8, cursor="hand2",
            command=lambda: self._switch_tab("login"))
        self.btn_login_tab.pack(side="left")

        self.btn_reg_tab = tk.Button(
            tab_bar, text="REGISTER", font=FONT_BTN,
            bg=BG_CARD, fg=TEXT_MUTED, relief="flat",
            padx=20, pady=8, cursor="hand2",
            command=lambda: self._switch_tab("register"))
        self.btn_reg_tab.pack(side="left", padx=(4, 0))

        # Login Form
        self.login_frame = tk.Frame(self.notebook_frame, bg=BG_MAIN)
        self._build_login_form()

        # Register Form
        self.reg_frame = tk.Frame(self.notebook_frame, bg=BG_MAIN)
        self._build_register_form()

        self._switch_tab("login")

    def _switch_tab(self, tab):
        self.tab_var.set(tab)
        if tab == "login":
            self.btn_login_tab.config(bg=SECONDARY, fg=TEXT_LIGHT)
            self.btn_reg_tab.config(bg=BG_CARD, fg=TEXT_MUTED)
            self.reg_frame.pack_forget()
            self.login_frame.pack(fill="both", expand=True)
        else:
            self.btn_reg_tab.config(bg=SECONDARY, fg=TEXT_LIGHT)
            self.btn_login_tab.config(bg=BG_CARD, fg=TEXT_MUTED)
            self.login_frame.pack_forget()
            self.reg_frame.pack(fill="both", expand=True)

    def _field(self, parent, label, show=None):
        tk.Label(parent, text=label, font=FONT_H3,
                 fg=TEXT_PRIMARY, bg=BG_MAIN, anchor="w").pack(fill="x", pady=(10, 2))
        e = make_entry(parent, width=35, show=show)
        e.pack(fill="x", ipady=6)
        return e

    def _build_login_form(self):
        f = self.login_frame
        tk.Label(f, text="Welcome Back!", font=FONT_H1,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w", pady=(0, 4))
        tk.Label(f, text="Sign in to your account", font=FONT_BODY,
                 fg=TEXT_MUTED, bg=BG_MAIN).pack(anchor="w", pady=(0, 16))

        self.login_user = self._field(f, "Username")
        self.login_pass = self._field(f, "Password", show="•")

        self.login_err = tk.Label(f, text="", font=FONT_SMALL,
                                  fg=DANGER, bg=BG_MAIN)
        self.login_err.pack(pady=(8, 0))

        make_button(f, "SIGN IN", self._do_login,
                    bg=SECONDARY, padx=40, pady=10).pack(pady=16, fill="x")

        self.login_user.bind("<Return>", lambda e: self.login_pass.focus())
        self.login_pass.bind("<Return>", lambda e: self._do_login())

    def _build_register_form(self):
        f = self.reg_frame
        tk.Label(f, text="Create Account", font=FONT_H1,
                 fg=TEXT_PRIMARY, bg=BG_MAIN).pack(anchor="w", pady=(0, 4))
        tk.Label(f, text="Fill in your details to get started", font=FONT_BODY,
                 fg=TEXT_MUTED, bg=BG_MAIN).pack(anchor="w", pady=(0, 10))

        row1 = tk.Frame(f, bg=BG_MAIN)
        row1.pack(fill="x")
        left_col = tk.Frame(row1, bg=BG_MAIN)
        left_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
        right_col = tk.Frame(row1, bg=BG_MAIN)
        right_col.pack(side="left", fill="x", expand=True, padx=(6, 0))

        def field_in(parent, label, show=None):
            tk.Label(parent, text=label, font=FONT_H3,
                     fg=TEXT_PRIMARY, bg=BG_MAIN, anchor="w").pack(fill="x", pady=(6, 2))
            e = make_entry(parent, show=show)
            e.pack(fill="x", ipady=5)
            return e

        self.reg_fname = field_in(left_col, "Full Name")
        self.reg_user  = field_in(right_col, "Username")
        self.reg_email = field_in(left_col, "Email")
        self.reg_phone = field_in(right_col, "Phone")
        self.reg_pass  = field_in(left_col, "Password", show="•")
        self.reg_pass2 = field_in(right_col, "Confirm Password", show="•")

        self.reg_err = tk.Label(f, text="", font=FONT_SMALL, fg=DANGER, bg=BG_MAIN)
        self.reg_err.pack(pady=(6, 0))

        make_button(f, "CREATE ACCOUNT", self._do_register,
                    bg=SUCCESS, padx=40, pady=10).pack(pady=12, fill="x")

    def _do_login(self):
        u = self.login_user.get().strip()
        p = self.login_pass.get().strip()
        if not u or not p:
            self.login_err.config(text="Please enter username and password.")
            return
        try:
            result = api.login(u, p)
            self.on_success(result["user"])
        except Exception as e:
            self.login_err.config(text=str(e))

    def _do_register(self):
        fname = self.reg_fname.get().strip()
        uname = self.reg_user.get().strip()
        email = self.reg_email.get().strip()
        phone = self.reg_phone.get().strip()
        pwd   = self.reg_pass.get().strip()
        pwd2  = self.reg_pass2.get().strip()

        if not all([fname, uname, email, pwd]):
            self.reg_err.config(text="Full name, username, email and password are required.")
            return
        if pwd != pwd2:
            self.reg_err.config(text="Passwords do not match.")
            return
        if len(pwd) < 6:
            self.reg_err.config(text="Password must be at least 6 characters.")
            return
        try:
            api.register(uname, email, pwd, fname, phone)
            messagebox.showinfo("Success", "Account created! Please log in.")
            self._switch_tab("login")
            self.login_user.delete(0, "end")
            self.login_user.insert(0, uname)
        except Exception as e:
            self.reg_err.config(text=str(e))
