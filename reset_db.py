import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "members.db")

with sqlite3.connect(db_path) as conn:
    cursor = conn.cursor()
    cursor.execute("DELETE FROM members")
    conn.commit()

print("✅ Database cleared successfully.")
