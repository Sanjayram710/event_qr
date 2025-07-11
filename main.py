from fastapi import FastAPI, Form, Request, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import sqlite3, os, csv, io
from datetime import datetime

app = FastAPI()
security = HTTPBasic()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://event-qr.onrender.com"],  # Replace with ngrok URL if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "event.db")

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                role TEXT,
                company TEXT,
                team_number TEXT,
                team_size INTEGER,
                zone INTEGER,
                hub INTEGER,
                table_number INTEGER,
                scanned INTEGER DEFAULT 0,
                created_at TEXT
            )
        """)
        conn.commit()

init_db()

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != ADMIN_USERNAME or credentials.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Unauthorized", headers={"WWW-Authenticate": "Basic"})
    return credentials

@app.get("/scan", response_class=HTMLResponse)
def scan_page(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request})

@app.post("/scan")
def scan_qr(
    name: str = Form(...),
    role: str = Form(...),
    company: str = Form(...),
    team_number: str = Form(...),
    team_size: int = Form(...)
):
    try:
        scanned_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()

            # Check duplicate entry
            cursor.execute("""
                SELECT * FROM members WHERE name=? AND role=? AND company=? AND team_number=?
            """, (name, role, company, team_number))
            if cursor.fetchone():
                return JSONResponse({"status": "duplicate", "message": "⚠️ Duplicate punch"})

            # Assign seat
            zone, hub, table_number = assign_seat(cursor, team_number, team_size)
            if not table_number:
                return JSONResponse({"status": "error", "message": "❌ No seats available"})

            cursor.execute("""
                INSERT INTO members (name, role, company, team_number, team_size, zone, hub, table_number, scanned, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """, (name, role, company, team_number, team_size, zone, hub, table_number, scanned_time))
            conn.commit()

        return JSONResponse({
            "status": "success",
            "name": name,
            "role": role,
            "company": company,
            "team_size": team_size,
            "team_number": team_number,
            "zone": zone,
            "hub": hub,
            "table": table_number,
            "scanned_time": scanned_time
        })
    except Exception as e:
        return JSONResponse({"status": "error", "message": f"Server error: {str(e)}"})

def assign_seat(cursor, team_number, team_size):
    max_zones = 4
    hubs_per_zone = 5
    tables_per_hub = 12
    seats_per_table = 8

    # Check if team is already seated
    cursor.execute("SELECT zone, hub, table_number FROM members WHERE team_number = ?", (team_number,))
    existing = cursor.fetchone()
    if existing:
        return existing[0], existing[1], existing[2]

    for zone in range(1, max_zones + 1):
        for hub in range(1, hubs_per_zone + 1):
            for table in range(1, tables_per_hub + 1):
                # Get current members in the table
                cursor.execute(
                    "SELECT SUM(team_size) FROM members WHERE zone=? AND hub=? AND table_number=? GROUP BY team_number",
                    (zone, hub, table)
                )
                rows = cursor.fetchall()
                occupied = sum([r[0] for r in rows]) if rows else 0

                # Check if full team can fit
                if occupied + team_size <= seats_per_table:
                    return zone, hub, table

    return None, None, None


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, credentials: HTTPBasicCredentials = Depends(verify_credentials)):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, role, company, team_number, team_size, zone, hub, table_number, created_at
            FROM members ORDER BY id DESC
        """)
        attendees = cursor.fetchall()
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "attendees": attendees
    })

@app.get("/admin/export")
def export_csv(credentials: HTTPBasicCredentials = Depends(verify_credentials)):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, role, company, team_number, team_size, zone, hub, table_number, created_at
            FROM members ORDER BY id DESC
        """)
        data = cursor.fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Role", "Company", "Team Number", "Team Size", "Zone", "Hub", "Table", "Scanned Time"])
    writer.writerows(data)
    output.seek(0)

    return StreamingResponse(output, media_type="text/csv", headers={
        "Content-Disposition": "attachment; filename=attendees.csv"
    })

@app.get("/admin/search")
def admin_search(query: str, credentials: HTTPBasicCredentials = Depends(verify_credentials)):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        like = f"%{query}%"
        cursor.execute("""
            SELECT name, role, company, team_number, team_size, zone, hub, table_number, created_at
            FROM members
            WHERE name LIKE ? OR role LIKE ? OR company LIKE ? OR team_number LIKE ?
            ORDER BY id DESC
        """, (like, like, like, like))
        return JSONResponse({"results": cursor.fetchall()})
