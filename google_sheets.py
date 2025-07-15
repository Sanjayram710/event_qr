import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_FILE = os.path.join(BASE_DIR, "google_sheets_creds.json")  # Your key file
SHEET_NAME = "Event Attendees"  # Make sure this Google Sheet exists and shared with the service account email

def append_member_to_sheet(row_data):
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, scope)
        client = gspread.authorize(creds)

        sheet = client.open(SHEET_NAME).sheet1
        sheet.append_row(row_data)

    except Exception as e:
        print("❌ Google Sheets error:", e)
