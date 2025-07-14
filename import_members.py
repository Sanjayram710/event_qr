import pandas as pd
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "event.db")
EXCEL_FILE = os.path.join(BASE_DIR, "members.xlsx")

# Read Excel and strip column names
df = pd.read_excel(EXCEL_FILE)
df.columns = df.columns.str.strip()

# Drop rows where any required column is missing
df = df.dropna(subset=["NAME", "ROLE", "COMPANY", "TEAM NUMBER", "TEAM SIZE"])

# Connect to the database
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Insert each valid row
for _, row in df.iterrows():
    name = str(row["NAME"]).strip()
    role = str(row["ROLE"]).strip()
    company = str(row["COMPANY"]).strip()
    team_number = str(row["TEAM NUMBER"]).strip()
    team_size = int(row["TEAM SIZE"])

    c.execute("""
        INSERT INTO all_members (name, role, company, team_number, team_size)
        VALUES (?, ?, ?, ?, ?)
    """, (name, role, company, team_number, team_size))

conn.commit()
conn.close()

print("✅ All members imported successfully.")
