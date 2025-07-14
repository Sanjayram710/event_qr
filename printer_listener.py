from fastapi import FastAPI, Form
from print_label import print_attendee_label

app = FastAPI()

@app.post("/print")
def print_label_endpoint(
    name: str = Form(...),
    role: str = Form(...),
    company: str = Form(...),
    zone: int = Form(...),
    hub: int = Form(...),
    table: int = Form(...)
):
    try:
        print_attendee_label(name, role, company, zone, hub, table)
        return {"status": "success", "message": "Label printed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
