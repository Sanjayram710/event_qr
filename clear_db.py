import sqlite3
import os

# Path to your database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "event.db")

# Connect and delete all rows
with sqlite3.connect(DB_PATH) as conn:
    cursor = conn.cursor()
    cursor.execute("DELETE FROM members")  # clear all attendee data
    conn.commit()

print("✅ All scanned data cleared successfully.")
