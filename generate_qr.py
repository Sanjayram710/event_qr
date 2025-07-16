import pandas as pd
import qrcode
import os

# Load Excel file
df = pd.read_excel("members.xlsx")

# Output folder
output_dir = "qr_codes"
os.makedirs(output_dir, exist_ok=True)

# Drop rows with missing required fields
df = df.dropna(subset=["NAME", "ROLE", "COMPANY", "TEAM NUMBER", "TEAM SIZE"])

# Generate QR codes
for index, row in df.iterrows():
    try:
        name = str(row["NAME"]).strip().upper()
        role = str(row["ROLE"]).strip().upper()
        company = str(row["COMPANY"]).strip().upper()
        team_number = str(row["TEAM NUMBER"]).strip()
        team_size = str(int(row["TEAM SIZE"]))

        # QR data format
        qr_data = f"{name},{role},{company},{team_number},{team_size}"

        # Generate QR
        qr = qrcode.make(qr_data)
        filename = f"{output_dir}/{name}.png"
        qr.save(filename)
        print(f"✅ Saved QR for {name} → {filename}")
    except Exception as e:
        print(f"❌ Skipped row due to error: {e}")
