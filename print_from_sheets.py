import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from print_label import print_attendee_label

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("service_account.json", scope)
client = gspread.authorize(creds)

sheet = client.open("Event QR Sheet").sheet1

def check_and_print_labels():
    rows = sheet.get_all_records()
    for idx, row in enumerate(rows, start=2):  # Skip header
        if str(row.get("Printed", "")).strip().lower() != "yes":
            name = row.get("Name", "")
            role = row.get("Role", "")
            company = row.get("Company", "")
            team_number = row.get("Team Number", "")
            team_size = row.get("Team Size", "")
            zone = row.get("Zone", "")
            hub = row.get("Hub", "")
            table = row.get("Table Number", "")

            print(f"🖨️ Printing label for {name} (Team {team_number}, Table {table})...")
            print_attendee_label(name, role, company, zone, hub, table)

            sheet.update_cell(idx, 10, "Yes")  # Column 10 = Printed
            time.sleep(1)

if __name__ == "__main__":
    print("🔁 Label printer is watching Google Sheet...")
    while True:
        check_and_print_labels()
        time.sleep(10)
