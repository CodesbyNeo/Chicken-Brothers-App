import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'Chicken Brothers Business Management System', 'chicken_brothers.db')

# Fallback to local db if the original path doesn't exist
if not os.path.exists(DB_PATH):
    DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'chicken_brothers.db')

def get_connection():
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            unit TEXT NOT NULL,
            quantity REAL NOT NULL DEFAULT 0,
            low_stock_threshold REAL NOT NULL DEFAULT 5,
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            event_date TEXT NOT NULL,
            location TEXT,
            notes TEXT,
            status TEXT DEFAULT 'planned',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contributions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            owner_name TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            item TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total REAL GENERATED ALWAYS AS (quantity * unit_price) STORED,
            created_at TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL,
            inventory_id INTEGER NOT NULL,
            quantity_used REAL NOT NULL,
            FOREIGN KEY (event_id) REFERENCES events(id),
            FOREIGN KEY (inventory_id) REFERENCES inventory(id)
        )
    ''')

    default_items = [
        ('Whole Chickens', 'units', 0, 5),
        ('Wors', 'kg', 0, 2),
        ('Spices', 'packets', 0, 2),
        ('Charcoal', 'bags', 0, 2),
        ('Pre-cut Chips', 'kg', 0, 5),
        ('Bread Rolls', 'packs', 0, 2),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO inventory (name, unit, quantity, low_stock_threshold)
        VALUES (?, ?, ?, ?)
    ''', default_items)

    conn.commit()
    conn.close()
