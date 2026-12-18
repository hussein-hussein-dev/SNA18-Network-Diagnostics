import sqlite3
import json
from diagnostic_engine import analyze
from statistics import mean

scenarios = {
    21: ("WEB", "SERVICE"),
    23: ("DNS", "SERVICE"),
    24: ("SSH", "SERVICE"),
    36: ("SSH", "CONNECTIVITY"),
    38: ("SSH", "ICMP")
}

records = []

with sqlite3.connect("sna18.db") as db:
    for rid, expected in scenarios.items():
        row = db.execute(
            "SELECT results FROM reports WHERE id=?",
            (rid,)
        ).fetchone()

        report = json.loads(row[0])
        checks = report["results"]

        basic = analyze(checks)
        full = analyze(
            checks, report.get("advanced", {})
        )

        def correct(issues):
            return any(
                (i["server"], i["category"]) == expected
                for i in issues
            )

        records.append({
            "report_id": rid,
            "expected_server": expected[0],
            "expected_category": expected[1],
            "raw_failure_detected": any(
                not v["ok"] for v in checks.values()
            ),
            "without_advanced": correct(basic),
            "full_engine": correct(full),
            "duration": report["duration"],
            "basic_checks": len(checks)
        })

summary = {
    "scenarios": records,
    "classification_accuracy_percent":
        100 * mean(r["full_engine"] for r in records),
    "without_advanced_accuracy_percent":
        100 * mean(r["without_advanced"] for r in records),
    "average_duration_seconds":
        round(mean(r["duration"] for r in records), 2)
}

with open("evaluation_summary.json", "w") as f:
    json.dump(summary, f, indent=4)

print(json.dumps(summary, indent=4))
