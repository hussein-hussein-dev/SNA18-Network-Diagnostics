import json
from advanced_diagnostics import run_command
from diagnostics import CONFIG, SERVERS

def run_extended_diagnostics():
    interface = CONFIG.get("interface", "enp0s8")

    commands = {
        "tracepath": [
            "tracepath", "-n", "-m", "5",
            SERVERS["SSH"]
        ],
        "nslookup": [
            "nslookup",
            CONFIG["dns_domain"],
            SERVERS["DNS"]
        ],
        "ethtool": [
            "ethtool", interface
        ],
        "arp": [
            "arp", "-an"
        ],
        "curl": [
            "curl", "-sS", "-I",
            "--max-time", "5",
            "--fail",
            f"http://{SERVERS['WEB']}:{CONFIG['http_port']}"
        ],
        "mtr": [
            "mtr", "-n", "-r", "-c", "3",
            SERVERS["SSH"]
        ],
        "lsof": [
            "lsof", "-nP", "-iTCP",
            "-sTCP:LISTEN"
        ],
        "tcpdump": [
            "tcpdump", "-i", interface,
            "-nn", "-c", "3",
            "host", SERVERS["SSH"]
        ]
    }

    results = {}

    for name, command in commands.items():
        if name == "tcpdump":
            results[name] = {
                "ok": None,
                "status": "ADMIN_REQUIRED",
                "evidence": "Run capture_packets.sh with administrator authorization.",
                "duration": 0
            }
            continue
        results[name] = run_command(
            command, timeout=30 if name == "mtr" else 10
        )

    return results

if __name__ == "__main__":
    print(json.dumps(
        run_extended_diagnostics(),
        indent=4
    ))
