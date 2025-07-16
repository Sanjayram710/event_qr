import gspread, os, json
from google.oauth2.service_account import Credentials

def append_member_to_sheet(data):
    print("🔍 [Sheets] Starting append_member_to_sheet()")
    creds_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
    print("🔐 [Sheets] Env var found?", bool(creds_json))

    try:
        creds_dict = json.loads(creds_json)
    except Exception as e:
        print("❌ [Sheets] Invalid JSON in env var:", e)
        return

    try:
        creds = Credentials.from_service_account_info(creds_dict, scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ])
        client = gspread.authorize(creds)
        sheet = client.open("Event QR Sheet").sheet1
    except Exception as e:
        print("❌ [Sheets] Authorization or open failed:", e)
        return

    try:
        print("✅ [Sheets] Attempting to append row:", data)
        sheet.append_row([
            data["scanned_time"],
            data["name"],
            data["role"],
            data["company"],
            data["team_number"],
            data["team_size"],
            data["zone"],
            data["hub"],
            data["table"],
            "Yes"
        ])
        print("✅ [Sheets] Append successful")
    except Exception as e:
        print("❌ [Sheets] Append failed:", e)
