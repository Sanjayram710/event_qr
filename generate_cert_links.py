 # generate_cert_links.py

start = 101
end = 211

html_lines = ["<ul>"]

for i in range(start, end + 1):
    cert_num = f"{i:03}"  # Format with leading zeros, e.g., 101 → "101"
    link = (
        f'<li><a href="https://identitysolutions.asia/certificates/'
        f'Google%20Cloud%20AI%20Day%20Certificate-{cert_num}.jpg" target="_blank">'
        f'Certificate {cert_num}</a></li>'
    )
    html_lines.append(link)

html_lines.append("</ul>")

# Save to HTML file
with open("cert_links.html", "w", encoding="utf-8") as f:
    f.write("\n".join(html_lines))

print("✅ Certificate links saved to cert_links.html")
