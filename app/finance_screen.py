import tkinter as tk
from tkinter import ttk, messagebox
from app.database import get_connection
from app.styles import *

EXPENSE_CATEGORIES = ["Stock", "Transport", "Packaging", "Equipment", "Charcoal/Gas", "Other"]


class FinanceScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self._build_ui()
        self._load_summary()

    def _build_ui(self):
        title_bar = tk.Frame(self, bg=BG_MAIN)
        title_bar.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(title_bar, text="💰 Finance & Reports",
                 font=FONT_XL, bg=BG_MAIN, fg=TEXT_DARK).pack(side="left")
        tk.Button(title_bar, text="+ Add Expense",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=16, pady=8, cursor="hand2",
                  command=self._expense_dialog).pack(side="right")
        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x", padx=24, pady=(8, 16))

        # Summary cards
        self.summary_frame = tk.Frame(self, bg=BG_MAIN)
        self.summary_frame.pack(fill="x", padx=24, pady=(0, 16))

        # Event profit section
        mid = tk.Frame(self, bg=BG_MAIN)
        mid.pack(fill="both", expand=True, padx=24)
        mid.columnconfigure(0, weight=1)
        mid.columnconfigure(1, weight=1)

        # Event selector for profit report
        left = tk.Frame(mid, bg=CARD_BG, relief="flat",
                         highlightbackground=CREAM_DARK, highlightthickness=1,
                         padx=16, pady=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(left, text="Event Profit Report",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        self.event_var = tk.StringVar()
        self.event_combo = ttk.Combobox(left, textvariable=self.event_var,
                                         font=FONT_SM, state="readonly")
        self.event_combo.pack(fill="x", pady=(8, 8), ipady=4)

        tk.Button(left, text="📊 Generate Report",
                  font=("Helvetica", 11, "bold"),
                  bg=BROWN, fg=WHITE, activebackground=BROWN_DARK,
                  relief="flat", padx=12, pady=8, cursor="hand2",
                  command=self._generate_report).pack(fill="x")

        self.report_frame = tk.Frame(left, bg=CARD_BG)
        self.report_frame.pack(fill="both", expand=True, pady=(12, 0))

        # Recent expenses
        right = tk.Frame(mid, bg=CARD_BG, relief="flat",
                          highlightbackground=CREAM_DARK, highlightthickness=1,
                          padx=16, pady=16)
        right.grid(row=0, column=1, sticky="nsew")

        tk.Label(right, text="Recent Expenses",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w")

        style = ttk.Style()
        style.configure("Finance.Treeview",
                         background=CARD_BG, foreground=TEXT_DARK,
                         fieldbackground=CARD_BG, rowheight=28,
                         font=("Helvetica", 10))
        style.configure("Finance.Treeview.Heading",
                         background=BROWN, foreground=WHITE,
                         font=("Helvetica", 10, "bold"))

        cols = ("date", "category", "description", "amount")
        self.expense_tree = ttk.Treeview(right, columns=cols,
                                          show="headings",
                                          style="Finance.Treeview", height=12)
        self.expense_tree.heading("date", text="Date")
        self.expense_tree.heading("category", text="Category")
        self.expense_tree.heading("description", text="Description")
        self.expense_tree.heading("amount", text="Amount")
        self.expense_tree.column("date", width=100)
        self.expense_tree.column("category", width=80)
        self.expense_tree.column("description", width=160)
        self.expense_tree.column("amount", width=80)
        self.expense_tree.pack(fill="both", expand=True, pady=(8, 0))

        self._load_events()
        self._load_expenses()

    def _load_summary(self):
        for w in self.summary_frame.winfo_children():
            w.destroy()

        conn = get_connection()
        income   = conn.execute("SELECT COALESCE(SUM(total),0) FROM sales").fetchone()[0]
        expenses = conn.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
        events   = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        conn.close()
        net = income - expenses

        for label, value, color in [
            ("💵 Total Income", f"R{income:,.2f}", SUCCESS),
            ("💸 Total Expenses", f"R{expenses:,.2f}", DANGER),
            ("📈 Net Profit/Loss", f"R{net:,.2f}", SUCCESS if net >= 0 else DANGER),
            ("📅 Events Tracked", str(events), BROWN),
        ]:
            card = tk.Frame(self.summary_frame, bg=CARD_BG, relief="flat",
                             highlightbackground=color, highlightthickness=2,
                             padx=16, pady=12)
            card.pack(side="left", padx=8, expand=True, fill="x")
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(card, text=label, font=("Helvetica", 10),
                     bg=CARD_BG, fg=TEXT_MED).pack(anchor="w", pady=(6, 0))
            tk.Label(card, text=value, font=("Georgia", 20, "bold"),
                     bg=CARD_BG, fg=color).pack(anchor="w")

    def _generate_report(self):
        for w in self.report_frame.winfo_children():
            w.destroy()

        selected = self.event_var.get()
        if not selected:
            tk.Label(self.report_frame, text="Select an event above",
                     font=FONT_SM, bg=CARD_BG, fg=TEXT_MED).pack(pady=20)
            return

        event_id = self._events_map.get(selected)
        conn = get_connection()
        income = conn.execute(
            "SELECT COALESCE(SUM(total),0) FROM sales WHERE event_id=?", (event_id,)
        ).fetchone()[0]
        expenses = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE event_id=?", (event_id,)
        ).fetchone()[0]
        contributions = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM contributions WHERE event_id=?", (event_id,)
        ).fetchone()[0]
        conn.close()

        profit = income - expenses
        net = profit - contributions

        rows = [
            ("💵 Sales Income", f"R{income:,.2f}", SUCCESS),
            ("💸 Expenses", f"R{expenses:,.2f}", DANGER),
            ("📈 Gross Profit", f"R{profit:,.2f}", SUCCESS if profit >= 0 else DANGER),
            ("💰 Contributions", f"R{contributions:,.2f}", BROWN),
            ("🏦 Net to Business", f"R{net:,.2f}", SUCCESS if net >= 0 else DANGER),
        ]
        for label, value, color in rows:
            row = tk.Frame(self.report_frame, bg=CREAM_DARK, padx=10, pady=6)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=FONT_SM,
                     bg=CREAM_DARK, fg=TEXT_DARK).pack(side="left")
            tk.Label(row, text=value, font=("Helvetica", 12, "bold"),
                     bg=CREAM_DARK, fg=color).pack(side="right")

    def _load_events(self):
        conn = get_connection()
        events = conn.execute(
            "SELECT id, name, event_date FROM events ORDER BY event_date DESC"
        ).fetchall()
        conn.close()
        self._events_map = {f"{e['name']} ({e['event_date']})": e['id'] for e in events}
        self.event_combo['values'] = list(self._events_map.keys())

    def _load_expenses(self):
        for row in self.expense_tree.get_children():
            self.expense_tree.delete(row)
        conn = get_connection()
        expenses = conn.execute(
            "SELECT date, category, description, amount FROM expenses ORDER BY date DESC LIMIT 50"
        ).fetchall()
        conn.close()
        for e in expenses:
            date = e['date'][:10] if e['date'] else ''
            self.expense_tree.insert("", "end", values=(
                date, e['category'], e['description'], f"R{e['amount']:.2f}"
            ))

    def _expense_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add Expense")
        dialog.geometry("400x420")
        dialog.configure(bg=BG_MAIN)
        dialog.resizable(False, False)

        tk.Label(dialog, text="💸 Add Expense",
                 font=FONT_LG, bg=BG_MAIN, fg=TEXT_DARK).pack(pady=(20, 4))
        tk.Frame(dialog, bg=ORANGE, height=3).pack(fill="x", padx=20, pady=(0, 16))

        form = tk.Frame(dialog, bg=BG_MAIN, padx=24)
        form.pack(fill="x")

        # Event (optional)
        tk.Label(form, text="Link to Event (optional)",
                 font=("Helvetica", 10, "bold"), bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(8, 0))
        event_var = tk.StringVar()
        event_combo = ttk.Combobox(form, textvariable=event_var,
                                    values=["(No event)"] + list(self._events_map.keys()),
                                    font=FONT_SM, state="readonly")
        event_combo.pack(fill="x", ipady=4)

        # Category
        tk.Label(form, text="Category", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(12, 0))
        cat_var = tk.StringVar()
        cat_combo = ttk.Combobox(form, textvariable=cat_var,
                                  values=EXPENSE_CATEGORIES,
                                  font=FONT_SM, state="readonly")
        cat_combo.pack(fill="x", ipady=4)

        # Description
        tk.Label(form, text="Description", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(12, 0))
        desc_entry = tk.Entry(form, font=FONT_SM, bg=WHITE, fg=TEXT_DARK,
                               relief="flat", highlightbackground=CREAM_DARK,
                               highlightthickness=1)
        desc_entry.pack(fill="x", ipady=6)

        # Amount
        tk.Label(form, text="Amount (R)", font=("Helvetica", 10, "bold"),
                 bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(12, 0))
        amount_entry = tk.Entry(form, font=FONT_SM, bg=WHITE, fg=TEXT_DARK,
                                 relief="flat", highlightbackground=CREAM_DARK,
                                 highlightthickness=1)
        amount_entry.pack(fill="x", ipady=6)

        def save():
            try:
                amount = float(amount_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Enter a valid amount!", parent=dialog)
                return
            category = cat_var.get()
            description = desc_entry.get()
            if not category or not description:
                messagebox.showerror("Error", "Category and description required!", parent=dialog)
                return
            selected_event = event_var.get()
            event_id = self._events_map.get(selected_event) if selected_event != "(No event)" else None

            conn = get_connection()
            conn.execute(
                "INSERT INTO expenses (event_id, category, description, amount) VALUES (?,?,?,?)",
                (event_id, category, description, amount)
            )
            conn.commit()
            conn.close()
            dialog.destroy()
            self._load_summary()
            self._load_expenses()
            messagebox.showinfo("Saved", f"Expense of R{amount:.2f} recorded!")

        tk.Button(dialog, text="Save Expense",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=20, pady=10, cursor="hand2",
                  command=save).pack(pady=16)
