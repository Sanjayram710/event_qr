from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, os
from datetime import datetime
from print_label import print_attendee_label

app = FastAPI()

# ✅ Add CORS middleware to allow phone requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://event-qr-9hxm.onrender.com"],  # You can restrict this to ["https://event-qr-9hxm.onrender.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

DB_PATH = os.path.join(BASE_DIR, "event.db")

# ✅ Initialize database
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS scanned_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            role TEXT,
            company TEXT,
            team_number TEXT,
            team_size INTEGER,
            zone TEXT,
            hub TEXT,
            table_no TEXT,
            scanned_time TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS all_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            role TEXT,
            company TEXT,
            team_number TEXT,
            team_size INTEGER
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ✅ Home page
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request})

# ✅ Scanner page (GET)
@app.get("/scan", response_class=HTMLResponse)
async def scan_page(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request})

# ✅ Scanner API (POST)
@app.post("/scan")
async def scan_member(
    name: str = Form(...),
    role: str = Form(...),
    company: str = Form(...),
    team_number: str = Form(...),
    team_size: int = Form(...)
):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT * FROM scanned_members WHERE name = ?", (name,))
    if c.fetchone():
        conn.close()
        return JSONResponse({"status": "duplicate"})

    zone, hub, table_no = assign_table(c, team_number, team_size)

    if not table_no:
        conn.close()
        return JSONResponse({"status": "error", "message": "No seats available"})

    scanned_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    c.execute("""
        INSERT INTO scanned_members (name, role, company, team_number, team_size, zone, hub, table_no, scanned_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, role, company, team_number, team_size, zone, hub, table_no, scanned_time))

    conn.commit()
    conn.close()

    print_attendee_label(name, role, company, zone, hub, table_no)

    return JSONResponse({
        "status": "success",
        "name": name,
        "team_number": team_number,
        "team_size": team_size,
        "zone": zone,
        "hub": hub,
        "table": table_no,
        "scanned_time": scanned_time
    })

# ✅ Admin dashboard
@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT * FROM scanned_members")
    scanned_members = c.fetchall()

    c.execute("SELECT COUNT(*) FROM all_members")
    total = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM scanned_members")
    attended = c.fetchone()[0]

    not_attended = total - attended

    conn.close()

    return templates.TemplateResponse("admin.html", {
        "request": request,
        "scanned_members": scanned_members,
        "total": total,
        "attended": attended,
        "not_attended": not_attended
    })

# ✅ Missing members route
@app.get("/admin/missing", response_class=HTMLResponse)
async def missing_members(request: Request):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT name, role, company, team_number, team_size FROM all_members")
    all_members = c.fetchall()

    c.execute("SELECT name FROM scanned_members")
    scanned = set(name[0] for name in c.fetchall())

    conn.close()

    missing = [
        {
            "name": row[0],
            "role": row[1],
            "company": row[2],
            "team_number": row[3],
            "team_size": row[4]
        }
        for row in all_members if row[0] not in scanned
    ]

    return templates.TemplateResponse("missing.html", {"request": request, "members": missing})

# ✅ Table assignment logic
def assign_table(cursor, team_number, team_size):
    zones = 4
    hubs_per_zone = 5
    tables_per_hub = 12
    seats_per_table = 8

    cursor.execute("SELECT zone, hub, table_no FROM scanned_members WHERE team_number = ?", (team_number,))
    assigned = cursor.fetchone()
    if assigned:
        return assigned

    for zone in range(1, zones + 1):
        for hub in range(1, hubs_per_zone + 1):
            for table in range(1, tables_per_hub + 1):
                cursor.execute("""
                    SELECT SUM(team_size) FROM scanned_members
                    WHERE zone=? AND hub=? AND table_no=?
                """, (zone, hub, table))
                current = cursor.fetchone()[0] or 0

                if current + team_size <= seats_per_table:
                    return str(zone), str(hub), str(table)

    return None, None, None
