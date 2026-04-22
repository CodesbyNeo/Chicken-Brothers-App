# 🍗 Chicken Brothers — Desktop Business Manager

[![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Tkinter](https://img.shields.io/badge/UI-Tkinter-pink?style=flat-square)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightblue?style=flat-square&logo=sqlite)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active%20Use-brightgreen?style=flat-square)]()

> **A real desktop business management app built for and actively used by Chicken Brothers — a catering business based in Johannesburg, South Africa.**

This is the desktop GUI upgrade of the [Chicken Brothers CLI System](https://github.com/CodesbyNeo/Chicken-Brothers). Built with Python, Tkinter, and SQLite — no server, no internet required. Just double-click and run.

---

## ✨ Features

### 🏠 Dashboard
- Live business stats — total events, income, expenses, net profit
- **Real-time revenue tracker** — select an active event and watch revenue update every 5 seconds as orders come in
- Per-item live breakdown (¼ Chicken, ½ Chicken, Wors Roll, Chips)
- Current stock levels with visual progress bars
- Low stock alerts on startup

### 📅 Events
- Create and manage catering jobs with date, location, and notes
- View financial summary per event (income, expenses, contributions, profit)
- Mark events as completed
- Color-coded event status

### 📦 Inventory
- Visual stock cards with progress bars for each ingredient
- Track: Whole Chickens, Wors, Spices, Charcoal, Pre-cut Chips, Bread Rolls
- Restock dialog — log quantity added and cost (auto-recorded as expense)
- Low stock warnings with red indicators

### 🧾 Record Sales
- Tap-to-order menu interface with + / − buttons
- Menu items: ¼ Chicken (R35), ½ Chicken (R65), Wors Roll (R40), Chips (R20), and combos
- Live order total that updates as items are added
- Submit order instantly to the database
- Linked to active event for real-time dashboard tracking

### 💰 Finance
- Overall business summary — total income, expenses, and net profit
- Per-event profit reports with full breakdown
- Expense tracking by category (Stock, Transport, Packaging, Equipment, Charcoal/Gas, Other)
- Recent expenses table

---

## 🎨 Design

Built with the Chicken Brothers brand identity:

| Element | Color |
|---------|-------|
| Background | `#111111` Near black |
| Cards | `#1A1A1A` Dark grey |
| Primary accent | `#FF197E` Hot pink (from logo) |
| Secondary accent | `#AC9422` Gold (from logo) |
| Text | `#FFFFFF` / `#CCCCCC` |

---

## 🏗️ Architecture

```
chicken-brothers-app/
├── main.py                  # App entry point + sidebar navigation
├── favicon.ico              # Chicken Brothers logo
├── app/
│   ├── __init__.py
│   ├── styles.py            # Brand colors + font constants
│   ├── database.py          # SQLite connection + schema setup
│   ├── dashboard.py         # Dashboard + live revenue ticker
│   ├── events_screen.py     # Events management
│   ├── inventory_screen.py  # Stock management
│   ├── sales_screen.py      # Order recording interface
│   └── finance_screen.py    # Expenses + profit reports
├── data/
│   └── chicken_brothers.db  # SQLite database (auto-created)
└── Launch Chicken Brothers.bat  # Windows double-click launcher
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Pillow (for logo rendering)

```bash
# Install dependencies
pip install Pillow

# Clone the repo
git clone https://github.com/CodesbyNeo/chicken-brothers-app.git
cd chicken-brothers-app

# Run the app
python main.py
```

### Windows — Double Click Launch
Just double-click **`Launch Chicken Brothers.bat`** — no terminal needed!

---

## 📊 Database Schema

| Table | Purpose |
|-------|---------|
| `inventory` | Stock items with quantities and low-stock thresholds |
| `events` | Catering jobs with date, location, and status |
| `contributions` | Capital contributed per owner per event |
| `sales` | Items sold per event with quantities and prices |
| `expenses` | Costs recorded per event or general |
| `stock_usage` | Ingredients used per event |

The database is automatically created on first launch at `data/chicken_brothers.db`.

---

## 🔄 Related Projects

This app is part of the Chicken Brothers business tools ecosystem:

| Project | Description |
|---------|-------------|
| [Chicken-Brothers (CLI)](https://github.com/CodesbyNeo/Chicken-Brothers) | Original terminal-based version |
| **Chicken-Brothers-App (this repo)** | Desktop GUI with live revenue tracking |

---

## 🚀 Roadmap

- [ ] FNB bank statement CSV import for automatic expense matching
- [ ] PDF receipt/report export
- [ ] Multi-event comparison charts
- [ ] Owner contribution split calculator
- [ ] Backup and restore database

---

## 👨‍💻 About

Built by **Neo Mohanoe** ([@CodesbyNeo](https://github.com/CodesbyNeo)) — a software developer from Johannesburg, South Africa. This app was built as a real-world portfolio project that solves an actual business problem.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Neo%20Mohanoe-0077B5?style=flat-square&logo=linkedin)](https://www.linkedin.com/in/neo-mohanoe-371b21322/)
[![GitHub](https://img.shields.io/badge/GitHub-CodesbyNeo-100000?style=flat-square&logo=github)](https://github.com/CodesbyNeo)

---

## 📄 License

MIT — feel free to use, modify, and build on this.
