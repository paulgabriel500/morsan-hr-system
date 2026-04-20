import sqlite3

conn = sqlite3.connect("hr.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT,
    position TEXT,
    salary REAL,
    date_hired TEXT
)
""")

conn.commit()
conn.close()

print("Database and table created successfully")