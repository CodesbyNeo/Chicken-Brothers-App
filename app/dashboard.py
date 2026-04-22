import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime
from app.database import get_connection
from app.styles import *


class DashboardScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self.active_event_id = None
        self.revenue_running = False
        self._build_ui()
        self._load_data()
        self._start_realtime_ticker()

    def _build_ui(self):
        # ── Page Title ────────────────────────────────────────
        title_bar = tk.Frame(self, bg=BG_MAIN)
        title_bar.pack(fill="x", padx=24, pady=(20, 0))

        tk.Label(title_bar, text="🍗 Dashboard", font=FONT_XL,
                 bg=BG_MAIN, fg=TEXT_DARK).pack(side="left")

        self.clock_label = tk.Label(title_bar, text="", font=FONT_SM,
                                     bg=BG_MAIN, fg=TEXT_MED)
        self.clock_label.pack(side="right")
        self._update_clock()

        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x", padx=24, pady=(8, 16))

        # ── Stats Row ─────────────────────────────────────────
        stats_frame = tk.Frame(self, bg=BG_MAIN)
        stats_frame.pack(fill="x", padx=24, pady=(0, 16))

        self.stat_cards = {}
        stats = [
            ("total_events", "📅 Total Events", "0", ORANGE),
            ("total_income",  "💵 Total Income",  "R0.00", SUCCESS),
            ("total_expenses","💸 Total Expenses","R0.00", DANGER),
            ("net_profit",    "📈 Net Profit",    "R0.00", BROWN),
        ]
        for i, (key, label, default, color) in enumerate(stats):
            card = self._stat_card(stats_frame, label, default, color)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            self.stat_cards[key] = card
            stats_frame.columnconfigure(i, weight=1)

        # ── Live Event Panel ──────────────────────────────────
        live_frame = tk.Frame(self, bg=BG_MAIN)
        live_frame.pack(fill="x", padx=24, pady=(0, 16))
        live_frame.columnconfigure(0, weight=3)
        live_frame.columnconfigure(1, weight=2)

        # Live Revenue Card
        rev_card = tk.Frame(live_frame, bg=CARD_BG, relief="flat",
                            highlightbackground=ORANGE, highlightthickness=2,
                            padx=20, pady=16)
        rev_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(rev_card, text="⚡ LIVE EVENT REVENUE",
                 font=("Helvetica", 10, "bold"), bg=CARD_BG,
                 fg=ORANGE).pack(anchor="w")

        self.live_event_label = tk.Label(rev_card, text="No active event selected",
                                          font=FONT_MD, bg=CARD_BG, fg=TEXT_MED)
        self.live_event_label.pack(anchor="w", pady=(4, 0))

        self.live_revenue_label = tk.Label(rev_card, text="R0.00",
                                            font=("Georgia", 48, "bold"),
                                            bg=CARD_BG, fg=ORANGE)
        self.live_revenue_label.pack(anchor="w")

        self.live_orders_label = tk.Label(rev_card, text="0 orders recorded",
                                           font=FONT_SM, bg=CARD_BG, fg=TEXT_MED)
        self.live_orders_label.pack(anchor="w")

        # Breakdown row
        breakdown = tk.Frame(rev_card, bg=CARD_BG)
        breakdown.pack(fill="x", pady=(12, 0))

        self.breakdown_labels = {}
        items = ["1/4 Chicken", "1/2 Chicken", "Wors Roll", "Chips"]
        for item in items:
            f = tk.Frame(breakdown, bg=CREAM_DARK, padx=8, pady=6)
            f.pack(side="left", padx=4)
            tk.Label(f, text=item, font=("Helvetica", 9), bg=CREAM_DARK,
                     fg=TEXT_MED).pack()
            lbl = tk.Label(f, text="0", font=("Georgia", 14, "bold"),
                           bg=CREAM_DARK, fg=BROWN)
            lbl.pack()
            self.breakdown_labels[item] = lbl

        # Event selector
        event_sel = tk.Frame(live_frame, bg=CARD_BG, relief="flat",
                              highlightbackground=CREAM_DARK, highlightthickness=1,
                              padx=16, pady=16)
        event_sel.grid(row=0, column=1, sticky="nsew")

        tk.Label(event_sel, text="🎯 Select Active Event",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")
        tk.Label(event_sel, text="Choose an event to track live revenue:",
                 font=FONT_XS, bg=CARD_BG, fg=TEXT_MED).pack(anchor="w", pady=(4, 8))

        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(event_sel, textvariable=self.event_var,
                                         font=FONT_SM, state="readonly", width=28)
        self.event_combo.pack(fill="x", pady=(0, 8))
        self.event_combo.bind("<<ComboboxSelected>>", self._on_event_selected)

        tk.Button(event_sel, text="🔴 Track This Event",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=12, pady=8, cursor="hand2",
                  command=self._activate_event).pack(fill="x", pady=(0, 8))

        tk.Button(event_sel, text="🔄 Refresh Now",
                  font=("Helvetica", 10),
                  bg=CREAM_DARK, fg=TEXT_DARK, relief="flat",
                  padx=8, pady=6, cursor="hand2",
                  command=self._load_data).pack(fill="x")

        # ── Stock & Alerts Row ────────────────────────────────
        bottom_frame = tk.Frame(self, bg=BG_MAIN)
        bottom_frame.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        bottom_frame.columnconfigure(0, weight=1)
        bottom_frame.columnconfigure(1, weight=1)

        # Stock overview
        stock_card = tk.Frame(bottom_frame, bg=CARD_BG, relief="flat",
                               highlightbackground=CREAM_DARK, highlightthickness=1,
                               padx=16, pady=16)
        stock_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(stock_card, text="📦 Current Stock Levels",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        self.stock_frame = tk.Frame(stock_card, bg=CARD_BG)
        self.stock_frame.pack(fill="both", expand=True, pady=(8, 0))

        # Alerts
        alerts_card = tk.Frame(bottom_frame, bg=CARD_BG, relief="flat",
                                highlightbackground=CREAM_DARK, highlightthickness=1,
                                padx=16, pady=16)
        alerts_card.grid(row=0, column=1, sticky="nsew")

        tk.Label(alerts_card, text="⚠️ Alerts & Notifications",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        self.alerts_frame = tk.Frame(alerts_card, bg=CARD_BG)
        self.alerts_frame.pack(fill="both", expand=True, pady=(8, 0))

    def _stat_card(self, parent, label, value, color):
        card = tk.Frame(parent, bg=CARD_BG, relief="flat",
                        highlightbackground=color, highlightthickness=2,
                        padx=16, pady=12)
        tk.Frame(card, bg=color, height=4).pack(fill="x")
        tk.Label(card, text=label, font=("Helvetica", 10),
                 bg=CARD_BG, fg=TEXT_MED).pack(anchor="w", pady=(8, 0))
        val_lbl = tk.Label(card, text=value, font=("Georgia", 22, "bold"),
                           bg=CARD_BG, fg=color)
        val_lbl.pack(anchor="w")
        card._value_label = val_lbl
        return card

    def _update_clock(self):
        now = datetime.now().strftime("%A, %d %B %Y  |  %H:%M:%S")
        self.clock_label.config(text=now)
        self.after(1000, self._update_clock)

    def _load_data(self):
        try:
            conn = get_connection()

            # Stats
            total_events = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
            total_income  = conn.execute("SELECT COALESCE(SUM(total),0) FROM sales").fetchone()[0]
            total_expenses= conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
            net = total_income - total_expenses

            self.stat_cards["total_events"]._value_label.config(text=str(total_events))
            self.stat_cards["total_income"]._value_label.config(text=f"R{total_income:,.2f}")
            self.stat_cards["total_expenses"]._value_label.config(text=f"R{total_expenses:,.2f}")
            color = SUCCESS if net >= 0 else DANGER
            self.stat_cards["net_profit"]._value_label.config(text=f"R{net:,.2f}", fg=color)

            # Events for combo
            events = conn.execute("SELECT id, name, event_date FROM events ORDER BY event_date DESC").fetchall()
            self._events_map = {f"{e['name']} ({e['event_date']})": e['id'] for e in events}
            self.event_combo['values'] = list(self._events_map.keys())

            # Stock
            for w in self.stock_frame.winfo_children():
                w.destroy()
            items = conn.execute("SELECT * FROM inventory ORDER BY name").fetchall()
            for item in items:
                row = tk.Frame(self.stock_frame, bg=CARD_BG)
                row.pack(fill="x", pady=2)
                status_color = DANGER if item['quantity'] <= item['low_stock_threshold'] else SUCCESS
                tk.Label(row, text="●", font=("Helvetica", 12),
                         bg=CARD_BG, fg=status_color).pack(side="left")
                tk.Label(row, text=f" {item['name']}",
                         font=FONT_SM, bg=CARD_BG, fg=TEXT_DARK).pack(side="left")
                tk.Label(row, text=f"{item['quantity']} {item['unit']}",
                         font=("Helvetica", 11, "bold"),
                         bg=CARD_BG, fg=status_color).pack(side="right")

                # Progress bar
                max_val = max(item['quantity'], item['low_stock_threshold'] * 2, 1)
                pct = min(item['quantity'] / max_val, 1.0)
                bar_bg = tk.Frame(row, bg=CREAM_DARK, height=4, width=80)
                bar_bg.pack(side="right", padx=8)
                bar_bg.pack_propagate(False)
                tk.Frame(bar_bg, bg=status_color,
                         height=4, width=int(80 * pct)).place(x=0, y=0)

            # Alerts
            for w in self.alerts_frame.winfo_children():
                w.destroy()
            low_items = [i for i in items if i['quantity'] <= i['low_stock_threshold']]
            if low_items:
                for item in low_items:
                    alert = tk.Frame(self.alerts_frame, bg="#FFF3CD",
                                     relief="flat", highlightbackground=WARNING,
                                     highlightthickness=1, padx=10, pady=6)
                    alert.pack(fill="x", pady=3)
                    tk.Label(alert, text=f"⚠️  {item['name']} is running low!",
                             font=("Helvetica", 10, "bold"),
                             bg="#FFF3CD", fg="#856404").pack(anchor="w")
                    tk.Label(alert, text=f"Only {item['quantity']} {item['unit']} remaining",
                             font=FONT_XS, bg="#FFF3CD", fg="#856404").pack(anchor="w")
            else:
                tk.Label(self.alerts_frame,
                         text="✅ All stock levels are good!",
                         font=FONT_MD, bg=CARD_BG, fg=SUCCESS).pack(pady=20)

            conn.close()
        except Exception as e:
            print(f"Dashboard load error: {e}")

    def _on_event_selected(self, event=None):
        pass

    def _activate_event(self):
        selected = self.event_var.get()
        if not selected:
            messagebox.showwarning("No Event", "Please select an event first!")
            return
        self.active_event_id = self._events_map.get(selected)
        self.live_event_label.config(text=f"Tracking: {selected}")
        self._refresh_live_revenue()

    def _refresh_live_revenue(self):
        if not self.active_event_id:
            return
        try:
            conn = get_connection()
            revenue = conn.execute(
                "SELECT COALESCE(SUM(total),0) FROM sales WHERE event_id=?",
                (self.active_event_id,)
            ).fetchone()[0]
            orders = conn.execute(
                "SELECT COALESCE(SUM(quantity),0) FROM sales WHERE event_id=?",
                (self.active_event_id,)
            ).fetchone()[0]

            # Per item breakdown
            for item_name, lbl in self.breakdown_labels.items():
                qty = conn.execute(
                    "SELECT COALESCE(SUM(quantity),0) FROM sales WHERE event_id=? AND item=?",
                    (self.active_event_id, item_name)
                ).fetchone()[0]
                lbl.config(text=str(int(qty)))

            conn.close()
            self.live_revenue_label.config(text=f"R{revenue:,.2f}")
            self.live_orders_label.config(text=f"{int(orders)} orders recorded")
        except Exception as e:
            print(f"Live revenue error: {e}")

    def _start_realtime_ticker(self):
        def tick():
            while True:
                if self.active_event_id:
                    try:
                        self._refresh_live_revenue()
                    except Exception:
                        pass
                time.sleep(5)

        t = threading.Thread(target=tick, daemon=True)
        t.start()
