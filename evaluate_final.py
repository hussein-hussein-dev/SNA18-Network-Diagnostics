import sqlite3
import json
from statistics import mean
from diagnostic_engine import analyze

scenarios = {
    45: ("HTTP Failure", "WEB", "SERVICE"),
    46: ("DNS Failure", "DNS", "SERVICE"),
    47: ("SSH Failure", "SSH", "SERVICE"),
    48: ("Network Failure", "SSH", "CONNECTIVITY"),
    49: ("ICMP Filtering", "SSH", "ICMP")
}

records = []

with sqlite3.connect("sna18.db") as db:
    for rid, (name, server, category) in scenarios.items():
        row = db.execute(
            "SELECT results FROM reports WHERE id=?",
            (rid,)
        ).fetchone()

        if row is None:
            raise ValueError(f"Missing report {rid}")

        report = json.loads(row[0])
        checks = report["results"]

        basic = analyze(checks)
        full = analyze(checks, report.get("advanced", {}))

        def correct(issues):
            return any(
                i["server"] == server
                and i["category"] == category
                for i in issues
            )

        records.append({
            "report_id": rid,
            "scenario": name,
            "expected_server": server,
            "expected_category": category,
            "raw_failure_detected": any(
                not v["ok"] for v in checks.values()
            ),
            "basic_correct": correct(basic),
            "full_correct": correct(full),
            "stored_correct": correct(report.get("issues", [])),
            "duration_seconds": report["duration"],
            "basic_checks": len(checks),
            "basic_hypotheses": basic,
            "full_hypotheses": full
        })

    healthy = []

    for rid in [44, 50]:
        row = db.execute(
            "SELECT results FROM reports WHERE id=?",
            (rid,)
        ).fetchone()

        report = json.loads(row[0])

        healthy.append({
            "report_id": rid,
            "status": report["status"],
            "false_alarms": len(report.get("issues", []))
        })

summary = {
    "failure_scenarios": len(records),
    "detection_accuracy_percent":
        100 * mean(r["raw_failure_detected"] for r in records),
    "basic_accuracy_percent":
        100 * mean(r["basic_correct"] for r in records),
    "full_accuracy_percent":
        100 * mean(r["full_correct"] for r in records),
    "stored_accuracy_percent":
        100 * mean(r["stored_correct"] for r in records),
    "average_duration_seconds":
        round(mean(r["duration_seconds"] for r in records), 2),
    "healthy_false_alarms":
        sum(r["false_alarms"] for r in healthy)
}

with open("final_evaluation.json", "w") as f:
    json.dump({
        "summary": summary,
        "scenarios": records,
        "healthy_reports": healthy
    }, f, indent=4)

print(json.dumps(summary, indent=4))
