from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/scan", response_class=HTMLResponse)
def scan_page(request: Request):
    return templates.TemplateResponse("scan.html", {"request": request})

@app.post("/scan")
async def scan_qr(
    name: str = Form(...),
    role: str = Form(...),
    company: str = Form(...),
    team_id: str = Form(...),
    team_size: int = Form(...)
):
    # process the form data here...
    return JSONResponse({
        "status": "success",
        "name": name,
        "role": role,
        "company": company,
        "team_size": team_size,
        "zone": 1,
        "hub": 1,
        "table": 1,
        "scanned_time": "2025-07-10 17:00:00"
    })
