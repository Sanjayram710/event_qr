import os
import json
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

# ✅ Debug: Check if the environment variable is loaded
print("✅ ENV loaded:", bool(os.getenv("GOOGLE_SERVICE_ACCOUNT")))

# ✅ Correct way to load credentials from environment variable
creds_info_str = os.getenv("GOOGLE_SERVICE_ACCOUNT")
creds_info = json.loads(creds_info_str)  # ✅ Convert string to dict
creds = service_account.Credentials.from_service_account_info(creds_info)

# ✅ Only the Sheet ID, not the full URL
sheet_id = "1kfY5l9rKQ4rp0IItGW7m8VeQABec2dBWVi5oWBh3eTI"
sheet_name = "Sheet1"

def append_member_to_sheet(data: dict):
    print("🔍 [Sheets] Starting append_member_to_sheet()")

    try:
        # ✅ Add timestamp before sending to Sheets
        data["time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        service = build("sheets", "v4", credentials=creds)
        sheet = service.spreadsheets()
        values = [[
            data["name"],
            data["role"],
            data["company"],
            data["team_number"],
            data["team_size"],
            data["zone"],
            data["hub"],
            data["table"],
            data["time"]
        ]]
        body = {"values": values}
        result = sheet.values().append(
            spreadsheetId=sheet_id,
            range=f"{sheet_name}!A1",
            valueInputOption="USER_ENTERED",
            body=body
        ).execute()
        print("✅ [Sheets] Row appended successfully!")

    except Exception as e:
        print("❌ [Sheets] Authorization or open failed:", e)
