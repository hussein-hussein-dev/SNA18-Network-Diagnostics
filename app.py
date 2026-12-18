from flask import Flask, jsonify, render_template
from diagnostics import run_diagnostics, CONFIG, SERVERS
from advanced_diagnostics import run_advanced_diagnostics
from diagnostic_engine import analyze
from auth import protect

import logging
import sqlite3
import json
import time

from pathlib import Path
from datetime import datetime, timezone

app = Flask(__name__)

DB_PATH = Path(__file__).with_name("sna18.db")

app.before_request(protect)

audit_logger = logging.getLogger("sna18.audit")
audit_logger.setLevel(logging.INFO)

handler = logging.FileHandler(
    Path(__file__).with_name("web_diagnostics.log")
)
handler.setFormatter(logging.Formatter("%(message)s"))
audit_logger.addHandler(handler)
audit_logger.propagate = False


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                status TEXT,
                results TEXT
            )
        """)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/diagnose", methods=["POST"])
def diagnose():

    start = time.monotonic()

    report = run_diagnostics()

    advanced = run_advanced_diagnostics()

    issues = analyze(
        report["results"],
        advanced
    )

    report["advanced"] = advanced

    report["issues"] = issues

    report["status"] = (
        "DEGRADED" if issues else "HEALTHY"
    )

    report["created_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    report["duration"] = round(
        time.monotonic() - start, 2
    )

    report["summary"] = {
        "total_checks": len(report["results"]),
        "passed": sum(
            1 for x in report["results"].values()
            if x["ok"]
        ),
        "failed": sum(
            1 for x in report["results"].values()
            if not x["ok"]
        ),
        "issues": len(issues)
    }

    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """
            INSERT INTO reports
            (created_at, status, results)
            VALUES (?, ?, ?)
            """,
            (
                report["created_at"],
                report["status"],
                json.dumps(report)
            )
        )

    audit_logger.info(json.dumps({
        "timestamp": report["created_at"],
        "level": "INFO",
        "event": "diagnostic_completed",
        "source": "WEB",
        "status": report["status"],
        "duration": report["duration"],
        "summary": report["summary"]
    }))

    return jsonify(report)


@app.route("/api/history")
def history():

    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute(
            """
            SELECT results FROM reports
            ORDER BY id DESC LIMIT 50
            """
        ).fetchall()

    return jsonify([
        json.loads(row[0]) for row in rows
    ])


@app.route("/api/topology")
def topology():

    return jsonify({
        "network": "SNA-NET",
        "subnet": "192.168.50.0/24",
        "nodes": [
            {
                "id": "WEB",
                "ip": SERVERS["WEB"],
                "service": "HTTP",
                "port": CONFIG["http_port"]
            },
            {
                "id": "DNS",
                "ip": SERVERS["DNS"],
                "service": "DNS",
                "port": 53
            },
            {
                "id": "SSH",
                "ip": SERVERS["SSH"],
                "service": "SSH",
                "port": CONFIG["ssh_port"]
            }
        ],
        "links": [
            {"source": "WEB", "target": "SNA-NET"},
            {"source": "DNS", "target": "SNA-NET"},
            {"source": "SSH", "target": "SNA-NET"}
        ]
    })



from flask import request
from werkzeug.exceptions import HTTPException

@app.errorhandler(Exception)
def handle_application_error(error):
    if isinstance(error, HTTPException):
        return error

    app.logger.exception("Application request failed")

    if request.path.startswith("/api/"):
        return jsonify({
            "status": "ERROR",
            "message": "Internal diagnostic error"
        }), 500

    return "Internal application error", 500


if __name__ == "__main__":
    init_db()
    app.run(
        host="127.0.0.1",
        port=5000
    )