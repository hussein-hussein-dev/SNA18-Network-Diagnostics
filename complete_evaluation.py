import json
import sqlite3
import statistics
from pathlib import Path

SCENARIOS = {
    45: ("HTTP service stopped", "WEB", "SERVICE"),
    46: ("DNS service stopped", "DNS", "SERVICE"),
    47: ("SSH service stopped", "SSH", "SERVICE"),
    48: ("SSH network interface disabled", "SSH", "CONNECTIVITY"),
    49: ("SSH ICMP replies disabled", "SSH", "ICMP")
}

EXPECTED_TESTS = {
    45: ["Check service status"],
    46: ["Check service status"],
    47: ["Check service status"],
    48: ["Inspect host route", "Inspect neighbor table",
         "Check target VM status"],
    49: ["Check ICMP kernel settings"]
}

DIRECT_TESTS = {
    45: "Check service status",
    46: "Check service status",
    47: "Check service status",
    49: "Check ICMP kernel settings"
}

from diagnostic_engine import analyze

records = []

with sqlite3.connect(
    "file:sna18.db?mode=ro", uri=True
) as db:

    for report_id, scenario in SCENARIOS.items():

        row = db.execute(
            "SELECT results FROM reports WHERE id=?",
            (report_id,)
        ).fetchone()

        if not row:
            raise RuntimeError(
                f"Missing report {report_id}"
            )

        report = json.loads(row[0])
        basic = report["results"]
        advanced = report.get("advanced", {})

        issues = analyze(basic, advanced)

        basic_count = len(basic)

        advanced_count = 0

        for name in [
            "latency", "traceroute",
            "host_routes", "ports"
        ]:
            advanced_count += len(
                advanced.get(name, {})
            )

        for name in [
            "interfaces", "routing", "dns_details",
            "listening_services", "neighbors"
        ]:
            advanced_count += int(name in advanced)

        extended = advanced.get("extended", {})

        extended_count = sum(
            item.get("status") != "ADMIN_REQUIRED"
            for item in extended.values()
            if isinstance(item, dict)
        )

        matched = next(
            (
                issue for issue in issues
                if issue["server"] == scenario[1]
                and issue["category"] == scenario[2]
            ),
            {}
        )

        recommended = (
            matched.get("recommended_test") or {}
        ).get("test")

        record = {
            "report_id": report_id,
            "scenario": scenario[0],
            "expected_server": scenario[1],
            "expected_category": scenario[2],
            "localization_correct": bool(matched),
            "basic_probe_count": basic_count,
            "advanced_probe_count": advanced_count,
            "extended_probe_count": extended_count,
            "total_probe_records": (
                basic_count +
                advanced_count +
                extended_count
            ),
            "duration_seconds": report["duration"],
            "hypothesis": matched.get("cause"),
            "explanation": matched.get("explanation"),
            "recommended_test": recommended,
            "recommendation_relevant": (
                recommended in EXPECTED_TESTS[report_id]
            ),
            "direct_confirmation_test": (
                recommended == DIRECT_TESTS.get(report_id)
                if report_id in DIRECT_TESTS
                else False
            )
        }

        records.append(record)

        print(
            f"Report {report_id}: "
            f"{scenario[0]} | "
            f"Probes={record['total_probe_records']} | "
            f"Localization={record['localization_correct']} | "
            f"Next test={recommended}"
        )

summary = {
    "scenarios": len(records),
    "localization_accuracy_percent": 100 * sum(
        x["localization_correct"] for x in records
    ) / len(records),
    "mean_basic_probe_count": statistics.mean(
        x["basic_probe_count"] for x in records
    ),
    "mean_full_probe_records": statistics.mean(
        x["total_probe_records"] for x in records
    ),
    "mean_duration_seconds": round(statistics.mean(
        x["duration_seconds"] for x in records
    ), 2),
    "relevant_recommendations": sum(
        x["recommendation_relevant"] for x in records
    ),
    "direct_confirmation_recommendations": sum(
        x["direct_confirmation_test"] for x in records
    )
}

output = {
    "summary": summary,
    "scenarios": records,
    "failure_case_analysis": [
        "Network interruption cannot uniquely distinguish "
        "host shutdown, link failure and routing failure.",
        "A closed TCP port does not uniquely identify "
        "a stopped service.",
        "ICMP suppression must not be confused with "
        "complete host unavailability.",
        "DNS timeout may originate from service failure, "
        "network filtering or configuration problems."
    ],
    "limitations": [
        "Probe counts represent stored probe records, "
        "not individual network packets.",
        "Recommendation relevance is assessed by the "
        "project author using predefined expected tests.",
        "No independent expert validation.",
        "Recommendations were not executed in this replay.",
        "No demonstrated reduction in executed probes.",
        "Five selected laboratory scenarios only."
    ]
}

Path(
    "documentation/complete_evaluation.json"
).write_text(json.dumps(output, indent=4))

print("\n===== FINAL EVALUATION SUMMARY =====")

for key, value in summary.items():
    print(f"{key}: {value}")

print("\nEVALUATION SAVED")
