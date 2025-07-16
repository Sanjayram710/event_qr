import gspread
from google.oauth2.service_account import Credentials

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file("service_account.json", scopes=scope)
client = gspread.authorize(creds)

sheet = client.open("Event QR Sheet").sheet1

try:
    sheet.append_row([
        "2025-07-16 12:00:00",
        "Test Name",
        "Engineer",
        "Test Company",
        "TeamX",
        4,
        "1",
        "2",
        "3",
        "Yes"
    ])
    print("✅ Test row appended successfully")
except Exception as e:
    print("❌ Google Sheets Error:", e)
