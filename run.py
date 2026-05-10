"""
Furniture Bazar — Main Entry Point
Starts Flask backend in a background thread, then launches Tkinter GUI.

Usage:
    python run.py
"""
import sys
import os
import threading
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


# ── 1. Start Flask backend ────────────────────────────────────────────────────
def _run_backend():
    from backend.main import app
    app.run(host="127.0.0.1", port=8000, debug=False, use_reloader=False)


def _wait_for_backend(timeout=20):
    import requests
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if requests.get("http://127.0.0.1:8000/health", timeout=1).status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.4)
    return False


# ── 2. Splash screen ──────────────────────────────────────────────────────────
def _show_splash_and_login():
    import tkinter as tk
    from tkinter import messagebox

    splash = tk.Tk()
    splash.title("Furniture Bazar")
    splash.geometry("420x240")
    splash.resizable(False, False)
    splash.configure(bg="#2C3E50")
    # centre
    splash.update_idletasks()
    x = (splash.winfo_screenwidth()  - 420) // 2
    y = (splash.winfo_screenheight() - 240) // 2
    splash.geometry(f"420x240+{x}+{y}")
    splash.overrideredirect(True)           # borderless splash

    tk.Label(splash, text="🪑", font=("Helvetica", 52),
             fg="#E67E22", bg="#2C3E50").pack(pady=(28, 4))
    tk.Label(splash, text="Furniture Bazar",
             font=("Helvetica", 22, "bold"),
             fg="white", bg="#2C3E50").pack()
    status_lbl = tk.Label(splash,
                           text="Starting backend server…",
                           font=("Helvetica", 10),
                           fg="#AAAAAA", bg="#2C3E50")
    status_lbl.pack(pady=10)

    # progress bar simulation
    bar_frame = tk.Frame(splash, bg="#1A2B3C", width=300, height=6)
    bar_frame.pack()
    bar_fill  = tk.Frame(bar_frame, bg="#E67E22", height=6, width=0)
    bar_fill.place(x=0, y=0)

    progress = [0]
    def _animate():
        if progress[0] < 280:
            progress[0] += 4
            bar_fill.config(width=progress[0])
        splash.after(60, _animate)
    _animate()

    def _open_login():
        splash.destroy()
        from gui.login_window import LoginWindow

        login_root = tk.Tk()
        login_root.withdraw()

        def on_success(user):
            login_root.destroy()
            _launch_main(user)

        LoginWindow(login_root, on_success)
        login_root.deiconify()
        login_root.mainloop()

    def _check():
        if _wait_for_backend(timeout=0.1):          # already up?
            status_lbl.config(text="✅  Backend ready — loading…")
            splash.after(500, _open_login)
        else:
            splash.after(200, _check)

    splash.after(100, _check)
    splash.mainloop()


# ── 3. Main application window ────────────────────────────────────────────────
def _launch_main(user):
    import tkinter as tk
    from gui.main_app import MainApp
    root = tk.Tk()
    MainApp(root, user)
    root.mainloop()


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  🪑  Furniture Bazar")
    print("=" * 50)
    print("  Starting Flask backend on http://127.0.0.1:8000")

    t = threading.Thread(target=_run_backend, daemon=True)
    t.start()

    # Give Flask a moment, then show splash (which polls for readiness)
    time.sleep(0.8)
    _show_splash_and_login()
