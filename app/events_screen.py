import tkinter as tk
from tkinter import ttk, messagebox
from app.database import get_connection
from app.styles import *


class EventsScreen(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self._build_ui()
        self._load_events()

    def _build_ui(self):
        # Title
        title_bar = tk.Frame(self, bg=BG_MAIN)
        title_bar.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(title_bar, text="📅 Events & Catering",
                 font=FONT_XL, bg=BG_MAIN, fg=TEXT_DARK).pack(side="left")
        tk.Button(title_bar, text="+ New Event",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=16, pady=8, cursor="hand2",
                  command=self._new_event_dialog).pack(side="right")
        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x", padx=24, pady=(8, 16))

        # Main layout
        main = tk.Frame(self, bg=BG_MAIN)
        main.pack(fill="both", expand=True, padx=24)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=3)

        # Events list
        list_card = tk.Frame(main, bg=CARD_BG, relief="flat",
                              highlightbackground=CREAM_DARK, highlightthickness=1,
                              padx=16, pady=16)
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(list_card, text="All Events", font=FONT_MD,
                 bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 8))

        # Treeview
        style = ttk.Style()
        style.configure("Chicken.Treeview",
                         background=CARD_BG, foreground=TEXT_DARK,
                         fieldbackground=CARD_BG, rowheight=32,
                         font=("Helvetica", 10))
        style.configure("Chicken.Treeview.Heading",
                         background=ORANGE, foreground=WHITE,
                         font=("Helvetica", 10, "bold"))
        style.map("Chicken.Treeview", background=[("selected", ORANGE_LIGHT)])

        cols = ("name", "date", "location", "status")
        self.tree = ttk.Treeview(list_card, columns=cols,
                                  show="headings", style="Chicken.Treeview",
                                  height=16)
        self.tree.heading("name", text="Event Name")
        self.tree.heading("date", text="Date")
        self.tree.heading("location", text="Location")
        self.tree.heading("status", text="Status")
        self.tree.column("name", width=160)
        self.tree.column("date", width=100)
        self.tree.column("location", width=100)
        self.tree.column("status", width=80)

        scroll = ttk.Scrollbar(list_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # Event detail panel
        self.detail_card = tk.Frame(main, bg=CARD_BG, relief="flat",
                                     highlightbackground=CREAM_DARK, highlightthickness=1,
                                     padx=20, pady=16)
        self.detail_card.grid(row=0, column=1, sticky="nsew")
        self._show_placeholder()

    def _show_placeholder(self):
        for w in self.detail_card.winfo_children():
            w.destroy()
        tk.Label(self.detail_card,
                 text="👆 Select an event to view details",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_MED).pack(expand=True)

    def _on_select(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        event_name = item['values'][0]
        conn = get_connection()
        ev = conn.execute("SELECT * FROM events WHERE name=?", (event_name,)).fetchone()
        if not ev:
            conn.close()
            return
        self._show_event_detail(dict(ev), conn)
        conn.close()

    def _show_event_detail(self, ev, conn):
        for w in self.detail_card.winfo_children():
            w.destroy()

        # Header
        header = tk.Frame(self.detail_card, bg=ORANGE, padx=12, pady=10)
        header.pack(fill="x", pady=(0, 12))
        tk.Label(header, text=ev['name'], font=FONT_LG,
                 bg=ORANGE, fg=WHITE).pack(side="left")
        status_color = SUCCESS if ev['status'] == 'completed' else WARNING
        tk.Label(header, text=ev['status'].upper(),
                 font=("Helvetica", 10, "bold"),
                 bg=status_color, fg=WHITE,
                 padx=8, pady=4).pack(side="right")

        # Info grid
        info = tk.Frame(self.detail_card, bg=CARD_BG)
        info.pack(fill="x", pady=(0, 12))
        fields = [("📅 Date", ev['event_date']),
                  ("📍 Location", ev.get('location') or 'N/A'),
                  ("📝 Notes", ev.get('notes') or 'None')]
        for label, value in fields:
            row = tk.Frame(info, bg=CREAM_DARK, padx=10, pady=6)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=("Helvetica", 10, "bold"),
                     bg=CREAM_DARK, fg=TEXT_MED, width=14, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=FONT_SM,
                     bg=CREAM_DARK, fg=TEXT_DARK).pack(side="left")

        # Financials
        income = conn.execute(
            "SELECT COALESCE(SUM(total),0) FROM sales WHERE event_id=?", (ev['id'],)
        ).fetchone()[0]
        expenses = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE event_id=?", (ev['id'],)
        ).fetchone()[0]
        contributions = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM contributions WHERE event_id=?", (ev['id'],)
        ).fetchone()[0]
        profit = income - expenses

        fin = tk.Frame(self.detail_card, bg=CARD_BG)
        fin.pack(fill="x", pady=(0, 12))
        tk.Label(fin, text="Financial Summary",
                 font=FONT_MD, bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", pady=(0, 6))

        for label, value, color in [
            ("💵 Sales Income", f"R{income:,.2f}", SUCCESS),
            ("💸 Expenses", f"R{expenses:,.2f}", DANGER),
            ("💰 Contributions", f"R{contributions:,.2f}", BROWN),
            ("📈 Gross Profit", f"R{profit:,.2f}", SUCCESS if profit >= 0 else DANGER),
        ]:
            row = tk.Frame(fin, bg=CARD_BG)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, font=FONT_SM,
                     bg=CARD_BG, fg=TEXT_MED).pack(side="left")
            tk.Label(row, text=value, font=("Helvetica", 12, "bold"),
                     bg=CARD_BG, fg=color).pack(side="right")

        # Action buttons
        btn_frame = tk.Frame(self.detail_card, bg=CARD_BG)
        btn_frame.pack(fill="x", pady=(8, 0))

        actions = [
            ("✅ Mark Complete", ORANGE, lambda: self._mark_complete(ev['id'])),
            ("🔄 Refresh", BROWN, self._load_events),
        ]
        for text, color, cmd in actions:
            tk.Button(btn_frame, text=text, font=("Helvetica", 10, "bold"),
                      bg=color, fg=WHITE, activebackground=ORANGE_DARK,
                      relief="flat", padx=10, pady=6, cursor="hand2",
                      command=cmd).pack(side="left", padx=4)

    def _mark_complete(self, event_id):
        conn = get_connection()
        conn.execute("UPDATE events SET status='completed' WHERE id=?", (event_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Done", "Event marked as completed!")
        self._load_events()

    def _load_events(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn = get_connection()
        events = conn.execute(
            "SELECT * FROM events ORDER BY event_date DESC"
        ).fetchall()
        conn.close()
        for ev in events:
            tag = "completed" if ev['status'] == 'completed' else "planned"
            self.tree.insert("", "end", values=(
                ev['name'], ev['event_date'],
                ev['location'] or '', ev['status']
            ), tags=(tag,))
        self.tree.tag_configure("completed", background="#E8F5E9")
        self.tree.tag_configure("planned", background=CARD_BG)

    def _new_event_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("New Catering Event")
        dialog.geometry("440x400")
        dialog.configure(bg=BG_MAIN)
        dialog.resizable(False, False)

        tk.Label(dialog, text="📅 Create New Event",
                 font=FONT_LG, bg=BG_MAIN, fg=TEXT_DARK).pack(pady=(20, 4))
        tk.Frame(dialog, bg=ORANGE, height=3).pack(fill="x", padx=20, pady=(0, 16))

        form = tk.Frame(dialog, bg=BG_MAIN)
        form.pack(fill="x", padx=24)

        fields = {}
        for label, placeholder in [
            ("Event Name", "e.g. Community Braai"),
            ("Date (YYYY-MM-DD)", "e.g. 2024-06-15"),
            ("Location", "e.g. Soweto"),
            ("Notes", "Optional notes"),
        ]:
            tk.Label(form, text=label, font=("Helvetica", 10, "bold"),
                     bg=BG_MAIN, fg=TEXT_DARK).pack(anchor="w", pady=(8, 0))
            entry = tk.Entry(form, font=FONT_SM, bg=WHITE,
                             fg=TEXT_DARK, relief="flat",
                             highlightbackground=CREAM_DARK,
                             highlightthickness=1)
            entry.insert(0, placeholder)
            entry.config(fg=TEXT_LIGHT)
            entry.bind("<FocusIn>", lambda e, ent=entry, ph=placeholder:
                       ent.delete(0, "end") or ent.config(fg=TEXT_DARK)
                       if ent.get() == ph else None)
            entry.pack(fill="x", ipady=6)
            fields[label] = entry

        def save():
            name = fields["Event Name"].get()
            date = fields["Date (YYYY-MM-DD)"].get()
            location = fields["Location"].get()
            notes = fields["Notes"].get()
            if not name or not date or name == "e.g. Community Braai":
                messagebox.showerror("Error", "Name and Date are required!", parent=dialog)
                return
            conn = get_connection()
            conn.execute(
                "INSERT INTO events (name, event_date, location, notes) VALUES (?,?,?,?)",
                (name, date, location, notes)
            )
            conn.commit()
            conn.close()
            dialog.destroy()
            self._load_events()
            messagebox.showinfo("Success", f"Event '{name}' created!")

        tk.Button(dialog, text="Create Event",
                  font=("Helvetica", 11, "bold"),
                  bg=ORANGE, fg=WHITE, activebackground=ORANGE_DARK,
                  relief="flat", padx=20, pady=10, cursor="hand2",
                  command=save).pack(pady=16)
