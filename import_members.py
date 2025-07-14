import sqlite3
import pandas as pd

# ✅ Load the Excel file (change the name if needed)
EXCEL_FILE = "members.xlsx"
df = pd.read_excel(EXCEL_FILE)

# ✅ Connect to your SQLite database
conn = sqlite3.connect("event.db")
cur = conn.cursor()

# ✅ Create table if not exists
cur.execute("""
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    role TEXT,
    company TEXT,
    team_size INTEGER,
    team_number INTEGER,
    scanned INTEGER DEFAULT 0
)
""")

# ✅ Clear existing members
cur.execute("DELETE FROM members")

# ✅ Insert each row into the members table
for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO members (name, role, company, team_size, team_number)
        VALUES (?, ?, ?, ?, ?)
    """, (
        row["NAME"],        # match Excel column exactly
        row["ROLE"],
        row["COMPANY"],
        row["TEAM SIZE"],
        row["TEAM NUMBER"]
    ))

conn.commit()
conn.close()
print("✅ Members imported successfully.")
