import sqlite3

DB_PATH = "accounting.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS parties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        state TEXT NOT NULL DEFAULT 'West Bengal',
        gstin TEXT,
        party_type TEXT NOT NULL DEFAULT 'customer'
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        hsn_code TEXT,
        price TEXT NOT NULL,
        gst_rate TEXT NOT NULL DEFAULT '18',
        stock INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_no TEXT NOT NULL UNIQUE,
        party_id INTEGER NOT NULL REFERENCES parties(id),
        supplier_state TEXT NOT NULL,
        invoice_date TEXT NOT NULL DEFAULT (date('now')),
        subtotal TEXT NOT NULL,
        cgst TEXT NOT NULL,
        sgst TEXT NOT NULL,
        igst TEXT NOT NULL,
        total TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS invoice_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER NOT NULL REFERENCES invoices(id),
        product_id INTEGER REFERENCES products(id),
        name TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        price TEXT NOT NULL,
        gst_rate TEXT NOT NULL,
        line_total TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        party_id INTEGER NOT NULL REFERENCES parties(id),
        invoice_id INTEGER REFERENCES invoices(id),
        amount TEXT NOT NULL,
        pay_date TEXT NOT NULL DEFAULT (date('now')),
        note TEXT
    );
    """)
    conn.commit()
    conn.close()