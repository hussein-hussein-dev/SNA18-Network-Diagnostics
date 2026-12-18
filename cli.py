import argparse
import json
import logging
import time
from pathlib import Path
from datetime import datetime, timezone

from diagnostics import run_diagnostics
from advanced_diagnostics import run_advanced_diagnostics
from diagnostic_engine import analyze

logging.basicConfig(
    filename=Path(__file__).with_name("diagnostics.log"),
    level=logging.INFO,
    format="%(message)s"
)

def main():
    parser = argparse.ArgumentParser(
        description="SNA-18 Network Diagnostics CLI"
    )

    parser.add_argument(
        "--mode",
        choices=["basic", "full"],
        default="full"
    )

    args = parser.parse_args()
    start = time.monotonic()

    try:
        report = run_diagnostics()

        advanced = {}

        if args.mode == "full":
            advanced = run_advanced_diagnostics()
            report["advanced"] = advanced

        issues = analyze(report["results"], advanced)

        report["issues"] = issues
        report["mode"] = args.mode
        report["status"] = "DEGRADED" if issues else "HEALTHY"
        report["duration"] = round(time.monotonic() - start, 2)
        report["timestamp"] = datetime.now(timezone.utc).isoformat()

        logging.info(json.dumps({
            "timestamp": report["timestamp"],
            "level": "INFO",
            "event": "diagnostic_completed",
            "source": "CLI",
            "report": report
        }))

        print(json.dumps(report, indent=4))

        return 1 if issues else 0

    except Exception as error:
        logging.error(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": "ERROR",
            "event": "diagnostic_failed",
            "error": str(error)
        }))

        print("Diagnostic error:", error)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
