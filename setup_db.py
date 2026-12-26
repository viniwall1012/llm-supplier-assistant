import sqlite3

conn = sqlite3.connect("freshmart.db")
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS invoices")
cur.execute("""
CREATE TABLE invoices (
    invoice_id  TEXT PRIMARY KEY,
    supplier    TEXT,
    amount      REAL,
    paid_amount REAL,
    status      TEXT,
    reason      TEXT
)""")

rows = [
    ("8812", "Sunrise Salsa Co", 5000.00, 4660.00, "PAID_SHORT", "Short payment of $340"),
    ("4521", "Sunrise Salsa Co", 1200.00, 0.00,    "REJECTED",   "Missing PO number"),
    ("9001", "Green Valley Farms", 8000.00, 0.00,  "ON_HOLD",    "Food safety certificate expired"),
    ("7300", "Green Valley Farms", 3500.00, 3500.00, "PAID",     None),
]
cur.executemany("INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?)", rows)
conn.commit()
conn.close()
print("freshmart.db created with", len(rows), "invoices")