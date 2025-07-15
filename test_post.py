import requests

url = "https://event-qr-9hxm.onrender.com/scan"
data = {
    "name": "UniqueTestXYZ",
    "role": "Engineer",
    "company": "IIT",
    "team_number": "77",
    "team_size": "4"
}



response = requests.post(url, data=data)

print("Status:", response.status_code)
print("Raw Text Response:\n", response.text)  # ✅ This line is important
