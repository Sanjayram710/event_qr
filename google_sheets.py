import gspread
from google.oauth2.service_account import Credentials

def append_member_to_sheet(data):
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file("service_account.json", scopes=scopes)

    client = gspread.authorize(creds)
    sheet = client.open("Live Attendee Sheet").sheet1  # change if your sheet name is different

    sheet.append_row([
        data["name"],
        data["role"],
        data["company"],
        data["team_number"],
        data["team_size"],
        data["zone"],
        data["hub"],
        data["table"],
        data["scanned_time"]
    ])
