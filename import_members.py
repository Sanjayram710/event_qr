import pandas as pd
import sqlite3

EXCEL_FILE = "members.xlsx"
DB_FILE = "event.db"

df = pd.read_excel(EXCEL_FILE)
df = df.dropna(subset=["NAME"])  # Skip empty rows

# Normalize column names
df.columns = [col.strip().upper() for col in df.columns]

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

c.execute("DELETE FROM all_members")  # Clear previous data

for _, row in df.iterrows():
    try:
        name = row["NAME"].strip()
        role = row["ROLE"].strip()
        company = row["COMPANY"].strip()
        team_number = str(row["TEAM NUMBER"]).strip()
        team_size = int(row["TEAM SIZE"])

        c.execute("""
            INSERT INTO all_members (name, role, company, team_number, team_size)
            VALUES (?, ?, ?, ?, ?)
        """, (name, role, company, team_number, team_size))
    except Exception as e:
        print(f"❌ Skipped row due to error: {e}")

conn.commit()
conn.close()

print("✅ All members imported successfully.")
