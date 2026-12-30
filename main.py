import sqlite3
from semantic_search import semantic_search
from llm import suggest_causes
from search import search_runbooks
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
import os
DB_PATH = os.getenv("DB_PATH", "alerts.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY,
            service TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

class Alert(BaseModel):
    service: str
    severity: Literal["info", "warning", "critical"]
    message: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/alerts", status_code=201)
def create_alert(alert: Alert):
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO alerts (service, severity, message) VALUES (?, ?, ?)",
        (alert.service, alert.severity, alert.message),
    )
    conn.commit()
    conn.close()
    return {"id": cur.lastrowid, **alert.model_dump()}

@app.get("/alerts")
def list_alerts():
    conn = get_db()
    rows = conn.execute("SELECT * FROM alerts").fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/alerts/{alert_id}")
def get_alert(alert_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return dict(row)

@app.get("/alerts/{alert_id}/runbooks")
def alert_runbooks(alert_id: int):
    alert = get_alert(alert_id)   # reuses your 404 check
    return search_runbooks(f"{alert['service']} {alert['message']}")

@app.post("/alerts/{alert_id}/diagnosis")
def diagnose(alert_id: int):
    alert = get_alert(alert_id)
    matches = semantic_search(f"{alert['service']} {alert['message']}")
    return {"runbooks": matches, "suggestion": suggest_causes(alert, matches)}
