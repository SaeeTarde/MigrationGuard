from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from migrationguard.checker import check_sql
from migrationguard.history import recent_scans, save_scan

app = FastAPI(title="MigrationGuard")
PAGE = Path(__file__).parent / "static" / "index.html"

class ScanRequest(BaseModel):
    sql: str

@app.get("/")
def home():
    return FileResponse(PAGE)

@app.post("/scan")
def scan(request: ScanRequest):
    if not request.sql.strip():
        raise HTTPException(400, "Enter some SQL first")
    issues = check_sql(request.sql)
    save_scan("web", [(i["rule"], i["severity"], i["statement"]) for i in issues])
    return {"issues": issues}

@app.get("/history")
def history():
    return recent_scans()