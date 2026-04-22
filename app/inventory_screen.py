import tkinter as tk
from tkinter import ttk, messagebox
from app.database import get_connection
from app.styles import *


class InventoryScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self._build_ui()
        self._load_inventory()

    def _build_ui(self):
        title_bar = tk.Frame(self, bg=BG_MAIN)
        title_bar.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(title_bar, text="📦 Inventory",
                 font=FONT_XL, bg=BG_MAIN, fg=TEXT_DARK).pack(side="left")
        tk.Button(title_bar, text="+ Restock Item",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=16, pady=8, cursor="hand2",
                  command=self._restock_dialog).pack(side="right")
        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x", padx=24, pady=(8, 16))

        # Scroll canvas
        canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg=BG_MAIN)

        self.scroll_frame.bind("<Configure>", lambda e:
            canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=24)
        scrollbar.pack(side="right", fill="y")

    def _load_inventory(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        conn = get_connection()
        items = conn.execute("SELECT * FROM inventory ORDER BY name").fetchall()
        conn.close()

        # Summary header
        low_count = sum(1 for i in items if i['quantity'] <= i['low_stock_threshold'])
        summary = tk.Frame(self.scroll_frame, bg=DANGER if low_count else SUCCESS,
                           padx=16, pady=10)
        summary.pack(fill="x", pady=(0, 16))
        msg = f"⚠️  {low_count} items are running low!" if low_count else "✅ All stock levels are healthy!"
        tk.Label(summary, text=msg, font=("Helvetica", 12, "bold"),
                 bg=DANGER if low_count else SUCCESS, fg=WHITE).pack(side="left")
        tk.Button(summary, text="🔄 Refresh",
                  font=("Helvetica", 10), bg=WHITE,
                  fg=DANGER if low_count else SUCCESS,
                  relief="flat", padx=8, pady=4, cursor="hand2",
                  command=self._load_inventory).pack(side="right")

        # Grid of stock cards
        grid = tk.Frame(self.scroll_frame, bg=BG_MAIN)
        grid.pack(fill="x")
        for i in range(3):
            grid.columnconfigure(i, weight=1)

        for idx, item in enumerate(items):
            row, col = divmod(idx, 3)
            self._stock_card(grid, item, row, col)

    def _stock_card(self, parent, item, row, col):
        is_low = item['quantity'] <= item['low_stock_threshold']
        border_color = DANGER if is_low else SUCCESS

        card = tk.Frame(parent, bg=CARD_BG, relief="flat",
                        highlightbackground=border_color, highlightthickness=2,
                        padx=16, pady=16)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        # Status indicator
        status_bar = tk.Frame(card, bg=border_color, height=4)
        status_bar.pack(fill="x", pady=(0, 10))

        tk.Label(card, text=item['name'], font=FONT_MD,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        # Quantity display
        qty_frame = tk.Frame(card, bg=CARD_BG)
        qty_frame.pack(fill="x", pady=(4, 0))
        tk.Label(qty_frame, text=str(item['quantity']),
                 font=("Georgia", 36, "bold"),
                 bg=CARD_BG, fg=border_color).pack(side="left")
        tk.Label(qty_frame, text=f"\n{item['unit']}",
                 font=FONT_SM, bg=CARD_BG, fg=TEXT_MED).pack(side="left", padx=4)

        # Progress bar
        max_val = max(item['quantity'], item['low_stock_threshold'] * 2, 1)
        pct = min(item['quantity'] / max_val, 1.0)

        bar_bg = tk.Frame(card, bg=CREAM_DARK, height=8)
        bar_bg.pack(fill="x", pady=(8, 4))
        bar_bg.pack_propagate(False)
        tk.Frame(bar_bg, bg=border_color, height=8,
                 width=int(200 * pct)).place(x=0, y=0)

        tk.Label(card, text=f"Low stock alert: {item['low_stock_threshold']} {item['unit']}",
                 font=FONT_XS, bg=CARD_BG, fg=TEXT_LIGHT).pack(anchor="w")

        if is_low:
            alert = tk.Label(card, text="⚠️  RESTOCK NEEDED",
                              font=("Helvetica", 9, "bold"),
                              bg="#FFF3CD", fg="#856404", padx=6, pady=3)
            alert.pack(fill="x", pady=(8, 0))

        tk.Button(card, text="📦 Restock",
                  font=("Helvetica", 10, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=8, pady=6, cursor="hand2",
                  command=lambda i=item: self._restock_dialog(i['id'], i['name'])).pack(
            fill="x", pady=(8, 0))

    def _restock_dialog(self, item_id=None, item_name=None):
        dialog = tk.Toplevel(self)
        dialog.title("Restock Item")
        dialog.geometry("380x360")
        dialog.configure(bg=BG_MAIN)
        dialog.resizable(False, False)

        tk.Label(dialog, text="📦 Restock Item",
                 font=FONT_LG, bg=BG_MAIN, fg=TEXT_DARK).pack(pady=(20, 4))
        tk.Frame(dialog, bg=ORANGE, height=3).pack(fill="x", padx=20, pady=(0, 16))

        form = tk.Frame(dialog, bg=BG_MAIN, padx=24)
        form.pack(fill="x")

        # Item selector
        tk.Label(form, text="Item", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(8, 0))
        conn = get_connection()
        items = conn.execute("SELECT id, name FROM inventory ORDER BY name").fetchall()
        conn.close()
        item_map = {i['name']: i['id'] for i in items}
        item_var = tk.StringVar(value=item_name or "")
        combo = ttk.Combobox(form, textvariable=item_var,
                              values=list(item_map.keys()),
                              font=FONT_SM, state="readonly")
        combo.pack(fill="x", ipady=4)

        # Quantity
        tk.Label(form, text="Quantity to Add", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(12, 0))
        qty_entry = tk.Entry(form, font=FONT_SM, bg=WHITE, fg=TEXT_DARK,
                              relief="flat", highlightbackground=CREAM_DARK,
                              highlightthickness=1)
        qty_entry.pack(fill="x", ipady=6)

        # Cost
        tk.Label(form, text="Total Cost (R)", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(12, 0))
        cost_entry = tk.Entry(form, font=FONT_SM, bg=WHITE, fg=TEXT_DARK,
                               relief="flat", highlightbackground=CREAM_DARK,
                               highlightthickness=1)
        cost_entry.pack(fill="x", ipady=6)

        def save():
            name = item_var.get()
            if not name:
                messagebox.showerror("Error", "Please select an item!", parent=dialog)
                return
            try:
                qty = float(qty_entry.get())
                cost = float(cost_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Enter valid numbers!", parent=dialog)
                return
            iid = item_map[name]
            conn = get_connection()
            conn.execute(
                "UPDATE inventory SET quantity = quantity + ?, updated_at = datetime('now','localtime') WHERE id = ?",
                (qty, iid)
            )
            conn.execute(
                "INSERT INTO expenses (category, description, amount) VALUES (?, ?, ?)",
                ("Stock", f"Restocked: {name}", cost)
            )
            conn.commit()
            conn.close()
            dialog.destroy()
            self._load_inventory()
            messagebox.showinfo("Success", f"Restocked {qty} {name} for R{cost:.2f}!")

        tk.Button(dialog, text="Save Restock",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=20, pady=10, cursor="hand2",
                  command=save).pack(pady=16)
