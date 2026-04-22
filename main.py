import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import initialize_db
from app.dashboard import DashboardScreen
from app.events_screen import EventsScreen
from app.inventory_screen import InventoryScreen
from app.sales_screen import SalesScreen
from app.finance_screen import FinanceScreen
from app.styles import *


class ChickenBrothersApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Chicken Brothers — Business Manager")
        self.geometry("1200x780")
        self.minsize(1000, 680)
        self.configure(bg=SIDEBAR_BG)

        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'favicon.ico')
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception:
            pass

        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 600
        y = (self.winfo_screenheight() // 2) - 390
        self.geometry(f"1200x780+{x}+{y}")

        initialize_db()
        self._build_ui()
        self._show_screen("dashboard")

    def _build_ui(self):
        # ── Sidebar ───────────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # ── Logo area ─────────────────────────────────────────
        logo_frame = tk.Frame(self.sidebar, bg=DARK_PANEL, padx=12, pady=12)
        logo_frame.pack(fill="x")

        # Logo image row
        logo_row = tk.Frame(logo_frame, bg=DARK_PANEL)
        logo_row.pack(fill="x")

        self._logo_img = None
        try:
            from PIL import Image, ImageTk
            logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'favicon.ico')
            if os.path.exists(logo_path):
                img = Image.open(logo_path).resize((44, 44), Image.LANCZOS)
                self._logo_img = ImageTk.PhotoImage(img)
                tk.Label(logo_row, image=self._logo_img,
                         bg=DARK_PANEL).pack(side="left", padx=(0, 10))
        except Exception:
            tk.Label(logo_row, text="🍗", font=("Arial", 28),
                     bg=DARK_PANEL, fg=PINK).pack(side="left", padx=(0, 10))

        text_col = tk.Frame(logo_row, bg=DARK_PANEL)
        text_col.pack(side="left")
        tk.Label(text_col, text="CHICKEN BROTHERS",
                 font=("Georgia", 11, "bold"),
                 bg=DARK_PANEL, fg=TEXT_BRIGHT).pack(anchor="w")
        tk.Label(text_col, text="Business Manager",
                 font=("Helvetica", 9),
                 bg=DARK_PANEL, fg=PINK).pack(anchor="w")

        # Pink divider
        tk.Frame(self.sidebar, bg=PINK, height=2).pack(fill="x")

        # Nav items
        self.nav_buttons = {}
        nav_items = [
            ("dashboard",  "⬡", "Dashboard"),
            ("events",     "◈", "Events"),
            ("inventory",  "◫", "Inventory"),
            ("sales",      "◉", "Record Sales"),
            ("finance",    "◈", "Finance"),
        ]

        nav_frame = tk.Frame(self.sidebar, bg=SIDEBAR_BG)
        nav_frame.pack(fill="x", pady=(12, 0))

        for key, icon, label in nav_items:
            btn = self._nav_button(nav_frame, label, key)
            self.nav_buttons[key] = btn

        # Bottom version
        tk.Frame(self.sidebar, bg="#1F1F1F", height=1).pack(
            fill="x", side="bottom", pady=(0, 4))
        tk.Label(self.sidebar, text="v1.0.0  •  Chicken Brothers",
                 font=("Helvetica", 8), bg=SIDEBAR_BG,
                 fg=TEXT_DIM).pack(side="bottom", pady=4)

        # ── Main content area ─────────────────────────────────
        self.content = tk.Frame(self, bg=BG_MAIN)
        self.content.pack(side="right", fill="both", expand=True)
        self.screens = {}

    def _nav_button(self, parent, label, key):
        frame = tk.Frame(parent, bg=SIDEBAR_BG, cursor="hand2")
        frame.pack(fill="x")

        # Pink left indicator bar
        indicator = tk.Frame(frame, bg=SIDEBAR_BG, width=3)
        indicator.pack(side="left", fill="y")

        inner = tk.Frame(frame, bg=SIDEBAR_BG, padx=14, pady=11)
        inner.pack(fill="x", side="left", expand=True)

        text_lbl = tk.Label(inner, text=label,
                             font=("Helvetica", 12),
                             bg=SIDEBAR_BG, fg=TEXT_MED, anchor="w")
        text_lbl.pack(side="left")

        def on_enter(e):
            if frame._active:
                return
            inner.config(bg=SIDEBAR_HOVER)
            text_lbl.config(bg=SIDEBAR_HOVER, fg=TEXT_LIGHT)

        def on_leave(e):
            if frame._active:
                return
            inner.config(bg=SIDEBAR_BG)
            text_lbl.config(bg=SIDEBAR_BG, fg=TEXT_MED)

        def on_click(e):
            self._show_screen(key)

        frame._active = False
        frame._inner = inner
        frame._text = text_lbl
        frame._indicator = indicator

        for widget in [frame, inner, text_lbl]:
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_click)

        return frame

    def _show_screen(self, key):
        for k, btn in self.nav_buttons.items():
            btn._active = False
            btn._inner.config(bg=SIDEBAR_BG)
            btn._text.config(bg=SIDEBAR_BG, fg=TEXT_MED,
                             font=("Helvetica", 12))
            btn._indicator.config(bg=SIDEBAR_BG)

        btn = self.nav_buttons[key]
        btn._active = True
        btn._inner.config(bg=SIDEBAR_HOVER)
        btn._text.config(bg=SIDEBAR_HOVER, fg=PINK,
                         font=("Helvetica", 12, "bold"))
        btn._indicator.config(bg=PINK)

        for screen in self.screens.values():
            screen.pack_forget()

        if key not in self.screens:
            screen_map = {
                "dashboard": DashboardScreen,
                "events":    EventsScreen,
                "inventory": InventoryScreen,
                "sales":     SalesScreen,
                "finance":   FinanceScreen,
            }
            self.screens[key] = screen_map[key](self.content)

        self.screens[key].pack(fill="both", expand=True)


def main():
    app = ChickenBrothersApp()
    app.mainloop()


if __name__ == "__main__":
    main()
