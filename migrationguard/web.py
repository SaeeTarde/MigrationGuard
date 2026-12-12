from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlglot.errors import SqlglotError

from migrationguard.checker import find_issues
from migrationguard.history import recent_scans, save_scan
from migrationguard.parser import parse_sql

app = FastAPI(title="MigrationGuard")
PAGE = Path(__file__).parent / "static" / "index.html"

class ScanRequest(BaseModel):
    sql: str

@app.get("/")
def home():
    return FileResponse(PAGE)

@app.post("/scan")
def scan(request: ScanRequest):
    try:
        statements = parse_sql(request.sql)
    except SqlglotError:
        raise HTTPException(400, "Could not parse this SQL")
    if not statements:
        raise HTTPException(400, "Enter some SQL first")
    issues = find_issues(statements)
    save_scan("web", [(i["rule"], i["severity"], i["statement"]) for i in issues])
    return {"issues": issues}

@app.get("/history")
def history():
    return recent_scans()