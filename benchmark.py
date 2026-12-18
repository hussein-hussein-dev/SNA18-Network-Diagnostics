import json
import time
from pathlib import Path
from statistics import mean, stdev

from diagnostics import run_diagnostics
from advanced_diagnostics import run_advanced_diagnostics
from diagnostic_engine import analyze

def counters():
    base = Path("/sys/class/net/enp0s8/statistics")
    return {
        k: int((base / k).read_text())
        for k in [
            "rx_bytes", "tx_bytes",
            "rx_packets", "tx_packets"
        ]
    }

results = {"basic": [], "full": []}

for trial in range(1, 6):
    for mode in ["basic", "full"]:
        before = counters()
        start = time.monotonic()

        report = run_diagnostics()

        if mode == "full":
            advanced = run_advanced_diagnostics()
            analyze(report["results"], advanced)

        duration = time.monotonic() - start
        after = counters()

        record = {
            "trial": trial,
            "duration": round(duration, 2),
            "bytes": (
                after["rx_bytes"] - before["rx_bytes"]
                + after["tx_bytes"] - before["tx_bytes"]
            ),
            "packets": (
                after["rx_packets"] - before["rx_packets"]
                + after["tx_packets"] - before["tx_packets"]
            )
        }

        results[mode].append(record)
        print(mode, record, flush=True)

summary = {}

for mode, records in results.items():
    summary[mode] = {
        "trials": len(records),
        "average_seconds": round(
            mean(r["duration"] for r in records), 2
        ),
        "standard_deviation": round(
            stdev(r["duration"] for r in records), 2
        ),
        "average_bytes": mean(
            r["bytes"] for r in records
        ),
        "average_packets": mean(
            r["packets"] for r in records
        )
    }

with open("final_benchmark.json", "w") as f:
    json.dump({
        "measurements": results,
        "summary": summary
    }, f, indent=4)

print("\n===== FINAL BENCHMARK =====")
print(json.dumps(summary, indent=4))
