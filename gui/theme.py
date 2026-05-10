"""
Theme constants and reusable widget helpers for Furniture Bazar GUI
"""
import tkinter as tk
from tkinter import ttk

# ── Colour Palette ────────────────────────────────────────────────────────────
PRIMARY      = "#2C3E50"   # dark navy
SECONDARY    = "#E67E22"   # warm orange
ACCENT       = "#F39C12"   # golden
BG_MAIN      = "#F5F5F0"   # off-white
BG_CARD      = "#FFFFFF"
BG_SIDEBAR   = "#2C3E50"
TEXT_PRIMARY = "#2C3E50"
TEXT_LIGHT   = "#FFFFFF"
TEXT_MUTED   = "#7F8C8D"
SUCCESS      = "#27AE60"
DANGER       = "#E74C3C"
WARNING      = "#F39C12"
INFO         = "#3498DB"
BORDER       = "#DDE1E7"
HOVER        = "#34495E"

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_TITLE   = ("Helvetica", 22, "bold")
FONT_H1      = ("Helvetica", 18, "bold")
FONT_H2      = ("Helvetica", 14, "bold")
FONT_H3      = ("Helvetica", 12, "bold")
FONT_BODY    = ("Helvetica", 11)
FONT_SMALL   = ("Helvetica", 9)
FONT_MONO    = ("Courier", 10)
FONT_BTN     = ("Helvetica", 11, "bold")

# ── Paddings ──────────────────────────────────────────────────────────────────
PAD_SM  = 6
PAD_MD  = 12
PAD_LG  = 20
PAD_XL  = 32


def apply_ttk_theme():
    """Apply custom ttk styles globally."""
    style = ttk.Style()
    style.theme_use("clam")

    # Treeview
    style.configure("Treeview",
        background=BG_CARD,
        foreground=TEXT_PRIMARY,
        fieldbackground=BG_CARD,
        font=FONT_BODY,
        rowheight=30,
        borderwidth=0,
    )
    style.configure("Treeview.Heading",
        background=PRIMARY,
        foreground=TEXT_LIGHT,
        font=FONT_H3,
        relief="flat",
        padding=(8, 6),
    )
    style.map("Treeview",
        background=[("selected", SECONDARY)],
        foreground=[("selected", TEXT_LIGHT)],
    )
    style.map("Treeview.Heading",
        background=[("active", HOVER)],
    )

    # Scrollbar
    style.configure("Vertical.TScrollbar",
        background=BG_MAIN,
        troughcolor=BG_MAIN,
        arrowcolor=TEXT_MUTED,
    )

    # Combobox
    style.configure("TCombobox",
        fieldbackground=BG_CARD,
        background=BG_CARD,
        foreground=TEXT_PRIMARY,
        font=FONT_BODY,
    )

    # Notebook
    style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
    style.configure("TNotebook.Tab",
        font=FONT_H3,
        padding=(16, 8),
        background=BG_MAIN,
        foreground=TEXT_MUTED,
    )
    style.map("TNotebook.Tab",
        background=[("selected", SECONDARY)],
        foreground=[("selected", TEXT_LIGHT)],
    )


# ── Reusable Widgets ──────────────────────────────────────────────────────────

def make_button(parent, text, command, bg=SECONDARY, fg=TEXT_LIGHT,
                font=FONT_BTN, padx=PAD_LG, pady=PAD_SM, **kwargs):
    btn = tk.Button(parent, text=text, command=command,
                    bg=bg, fg=fg, font=font,
                    padx=padx, pady=pady,
                    relief="flat", cursor="hand2",
                    activebackground=HOVER, activeforeground=TEXT_LIGHT,
                    **kwargs)
    btn.bind("<Enter>", lambda e: btn.config(bg=HOVER if bg != DANGER else "#C0392B"))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def make_entry(parent, width=30, show=None, font=FONT_BODY, **kwargs):
    entry = tk.Entry(parent, width=width, font=font,
                     bg=BG_CARD, fg=TEXT_PRIMARY,
                     relief="solid", bd=1,
                     highlightthickness=1,
                     highlightbackground=BORDER,
                     highlightcolor=SECONDARY,
                     **kwargs)
    if show:
        entry.config(show=show)
    return entry


def make_label(parent, text, font=FONT_BODY, fg=TEXT_PRIMARY, **kwargs):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=kwargs.pop("bg", BG_CARD), **kwargs)


def make_card(parent, **kwargs):
    frame = tk.Frame(parent, bg=BG_CARD,
                     relief="flat", bd=0,
                     highlightthickness=1,
                     highlightbackground=BORDER,
                     **kwargs)
    return frame


def make_section_header(parent, title, bg=BG_MAIN):
    frame = tk.Frame(parent, bg=bg)
    tk.Label(frame, text=title, font=FONT_H1,
             fg=TEXT_PRIMARY, bg=bg).pack(side="left")
    tk.Frame(frame, height=2, bg=SECONDARY).pack(
        side="left", fill="x", expand=True, padx=(12, 0), pady=8)
    return frame


def add_scrollbar(parent, widget, orient="vertical"):
    if orient == "vertical":
        sb = ttk.Scrollbar(parent, orient="vertical", command=widget.yview)
        widget.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
    else:
        sb = ttk.Scrollbar(parent, orient="horizontal", command=widget.xview)
        widget.configure(xscrollcommand=sb.set)
        sb.pack(side="bottom", fill="x")
    return sb


def stat_card(parent, label, value, color=PRIMARY, icon=""):
    card = tk.Frame(parent, bg=color, padx=PAD_LG, pady=PAD_MD)
    tk.Label(card, text=f"{icon} {label}", font=FONT_SMALL,
             fg="#FFFFFF99", bg=color).pack(anchor="w")
    tk.Label(card, text=str(value), font=("Helvetica", 26, "bold"),
             fg=TEXT_LIGHT, bg=color).pack(anchor="w")
    return card


def scrollable_frame(parent, bg=BG_MAIN):
    """Returns (outer_frame, inner_canvas_frame)"""
    container = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(container, bg=bg, highlightthickness=0)
    sb = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)

    inner.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)

    sb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    # Mouse wheel
    def _on_mousewheel(e):
        canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    return container, inner
