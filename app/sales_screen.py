import tkinter as tk
from tkinter import ttk, messagebox
from app.database import get_connection
from app.styles import *

MENU_ITEMS = {
    "1/4 Chicken":  35.00,
    "1/2 Chicken":  65.00,
    "Wors Roll":    40.00,
    "Chips":        20.00,
    "1/4 + Chips":  50.00,
    "1/2 + Chips":  80.00,
}


class SalesScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self.selected_event_id = None
        self.order_items = {}
        self._build_ui()
        self._load_events()

    def _build_ui(self):
        title_bar = tk.Frame(self, bg=BG_MAIN)
        title_bar.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(title_bar, text="🧾 Record Sales",
                 font=FONT_XL, bg=BG_MAIN, fg=TEXT_DARK).pack(side="left")
        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x", padx=24, pady=(8, 16))

        main = tk.Frame(self, bg=BG_MAIN)
        main.pack(fill="both", expand=True, padx=24)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=3)

        # Left: Event selector + order summary
        left = tk.Frame(main, bg=CARD_BG, relief="flat",
                         highlightbackground=CREAM_DARK, highlightthickness=1,
                         padx=16, pady=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(left, text="Select Event", font=FONT_MD,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")
        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(left, textvariable=self.event_var,
                                         font=FONT_SM, state="readonly")
        self.event_combo.pack(fill="x", pady=(4, 12), ipady=4)
        self.event_combo.bind("<<ComboboxSelected>>", self._on_event_select)

        tk.Frame(left, bg=CREAM_DARK, height=1).pack(fill="x", pady=8)

        tk.Label(left, text="Order Summary", font=FONT_MD,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(4, 8))

        self.summary_frame = tk.Frame(left, bg=CARD_BG)
        self.summary_frame.pack(fill="both", expand=True)

        tk.Frame(left, bg=CREAM_DARK, height=1).pack(fill="x", pady=8)

        total_row = tk.Frame(left, bg=CREAM_DARK, padx=12, pady=10)
        total_row.pack(fill="x")
        tk.Label(total_row, text="Order Total:",
                 font=("Helvetica", 12, "bold"),
                 bg=CREAM_DARK, fg=TEXT_DARK).pack(side="left")
        self.order_total_label = tk.Label(total_row, text="R0.00",
                                           font=("Georgia", 18, "bold"),
                                           bg=CREAM_DARK, fg=ORANGE)
        self.order_total_label.pack(side="right")

        tk.Button(left, text="✅ Submit Order",
                  font=("Helvetica", 12, "bold"),
                  bg=SUCCESS, fg=WHITE, activebackground="#1E8449",
                  relief="flat", padx=16, pady=12, cursor="hand2",
                  command=self._submit_order).pack(fill="x", pady=(12, 4))
        tk.Button(left, text="🗑️ Clear Order",
                  font=("Helvetica", 10),
                  bg=CREAM_DARK, fg=TEXT_DARK, relief="flat",
                  padx=8, pady=6, cursor="hand2",
                  command=self._clear_order).pack(fill="x")

        # Right: Menu grid
        right = tk.Frame(main, bg=CARD_BG, relief="flat",
                          highlightbackground=CREAM_DARK, highlightthickness=1,
                          padx=16, pady=16)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="🍗 Menu — Tap to Add",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 12))

        menu_grid = tk.Frame(right, bg=CARD_BG)
        menu_grid.pack(fill="both", expand=True)
        for i in range(3):
            menu_grid.columnconfigure(i, weight=1)

        for idx, (item, price) in enumerate(MENU_ITEMS.items()):
            row, col = divmod(idx, 3)
            self._menu_card(menu_grid, item, price, row, col)

    def _menu_card(self, parent, item, price, row, col):
        card = tk.Frame(parent, bg=ORANGE, relief="flat",
                        highlightbackground=ORANGE_DARK, highlightthickness=1,
                        padx=12, pady=12, cursor="hand2")
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")

        tk.Label(card, text=item, font=("Georgia", 13, "bold"),
                 bg=ORANGE, fg=WHITE).pack()
        tk.Label(card, text=f"R{price:.2f}",
                 font=("Helvetica", 16, "bold"),
                 bg=ORANGE, fg=GOLD).pack()

        count_frame = tk.Frame(card, bg=ORANGE_DARK, padx=8, pady=4)
        count_frame.pack(fill="x", pady=(8, 0))

        def minus(i=item):
            if i in self.order_items and self.order_items[i] > 0:
                self.order_items[i] -= 1
                self._update_summary()

        def plus(i=item):
            self.order_items[i] = self.order_items.get(i, 0) + 1
            self._update_summary()

        tk.Button(count_frame, text="−", font=("Helvetica", 14, "bold"),
                  bg=ORANGE_DARK, fg=WHITE, relief="flat",
                  padx=8, cursor="hand2", command=minus).pack(side="left")

        count_lbl = tk.Label(count_frame, text="0",
                              font=("Georgia", 14, "bold"),
                              bg=ORANGE_DARK, fg=WHITE, width=3)
        count_lbl.pack(side="left", expand=True)
        self.order_items.setdefault(item, 0)

        tk.Button(count_frame, text="+", font=("Helvetica", 14, "bold"),
                  bg=ORANGE_DARK, fg=WHITE, relief="flat",
                  padx=8, cursor="hand2", command=plus).pack(side="right")

        card._count_label = count_lbl
        card.bind("<Button-1>", lambda e, i=item: plus(i))

        # Store reference for updating count display
        if not hasattr(self, '_menu_cards'):
            self._menu_cards = {}
        self._menu_cards[item] = count_lbl

    def _update_summary(self):
        for w in self.summary_frame.winfo_children():
            w.destroy()

        total = 0
        for item, qty in self.order_items.items():
            if qty > 0:
                price = MENU_ITEMS[item]
                subtotal = qty * price
                total += subtotal
                row = tk.Frame(self.summary_frame, bg=CARD_BG)
                row.pack(fill="x", pady=2)
                tk.Label(row, text=f"{item} x{qty}",
                         font=FONT_SM, bg=CARD_BG, fg=TEXT_DARK).pack(side="left")
                tk.Label(row, text=f"R{subtotal:.2f}",
                         font=("Helvetica", 11, "bold"),
                         bg=CARD_BG, fg=ORANGE).pack(side="right")

        self.order_total_label.config(text=f"R{total:.2f}")

        # Update count labels on menu cards
        for item, lbl in self._menu_cards.items():
            qty = self.order_items.get(item, 0)
            lbl.config(text=str(qty),
                       fg=GOLD if qty > 0 else WHITE)

    def _clear_order(self):
        self.order_items = {k: 0 for k in MENU_ITEMS}
        self._update_summary()

    def _submit_order(self):
        if not self.selected_event_id:
            messagebox.showwarning("No Event", "Please select an event first!")
            return

        has_items = any(q > 0 for q in self.order_items.values())
        if not has_items:
            messagebox.showwarning("Empty Order", "Add items to the order first!")
            return

        conn = get_connection()
        for item, qty in self.order_items.items():
            if qty > 0:
                price = MENU_ITEMS[item]
                conn.execute(
                    "INSERT INTO sales (event_id, item, quantity, unit_price) VALUES (?,?,?,?)",
                    (self.selected_event_id, item, qty, price)
                )
        conn.commit()
        conn.close()

        total = sum(MENU_ITEMS[i] * q for i, q in self.order_items.items() if q > 0)
        messagebox.showinfo("Order Saved!", f"✅ Order of R{total:.2f} recorded!")
        self._clear_order()

    def _on_event_select(self, event=None):
        selected = self.event_var.get()
        self.selected_event_id = self._events_map.get(selected)

    def _load_events(self):
        conn = get_connection()
        events = conn.execute(
            "SELECT id, name, event_date FROM events ORDER BY event_date DESC"
        ).fetchall()
        conn.close()
        self._events_map = {f"{e['name']} ({e['event_date']})": e['id'] for e in events}
        self.event_combo['values'] = list(self._events_map.keys())
