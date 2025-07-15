# google_sheets.py
import gspread
from google.oauth2.service_account import Credentials

def append_member_to_sheet(data):
    try:
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_file("service_account.json", scopes=scopes)
        client = gspread.authorize(creds)

        sheet = client.open("Live Attendee Sheet").sheet1  # ✅ must match exact title

        sheet.append_row(data)

        print("✅ Row pushed to Google Sheets:", data)

    except Exception as e:
        print("❌ Google Sheets Error:", e)
