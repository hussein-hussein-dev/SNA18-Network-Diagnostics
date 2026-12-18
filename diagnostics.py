import subprocess
import socket
import requests
import dns.resolver
import json
import time

from pathlib import Path

CONFIG = json.loads(
    Path(__file__).with_name("config.json").read_text()
)

SERVERS = {
    "WEB": CONFIG["web_ip"],
    "DNS": CONFIG["dns_ip"],
    "SSH": CONFIG["ssh_ip"]
}


def check_ping(ip):
    try:
        result = subprocess.run(
            ["ping", "-c", "3", "-W", "2", ip],
            capture_output=True,
            text=True,
            timeout=10
        )
        return {
            "ok": result.returncode == 0,
            "evidence": result.stdout
        }
    except Exception as e:
        return {"ok": False, "evidence": str(e)}


def check_port(ip, port):
    try:
        with socket.create_connection((ip, port), timeout=3):
            return {"ok": True, "evidence": "Port open"}
    except Exception as e:
        return {"ok": False, "evidence": str(e)}


def check_http():
    try:
        r = requests.get(
            f"http://{CONFIG['web_ip']}:{CONFIG['http_port']}",
            timeout=5
        )
        return {
            "ok": r.status_code == 200,
            "evidence": f"HTTP {r.status_code}"
        }
    except Exception as e:
        return {"ok": False, "evidence": str(e)}


def check_dns():
    try:
        resolver = dns.resolver.Resolver(configure=False)
        resolver.nameservers = [CONFIG["dns_ip"]]
        resolver.lifetime = 3
        answer = resolver.resolve(CONFIG["dns_domain"], "A")
        ips = [str(x) for x in answer]
        return {
            "ok": CONFIG["web_ip"] in ips,
            "evidence": ", ".join(ips)
        }
    except Exception as e:
        return {"ok": False, "evidence": str(e)}


def run_diagnostics():
    start = time.monotonic()

    results = {
        "WEB_PING": check_ping(SERVERS["WEB"]),
        "DNS_PING": check_ping(SERVERS["DNS"]),
        "SSH_PING": check_ping(SERVERS["SSH"]),
        "HTTP": check_http(),
        "DNS": check_dns(),
        "SSH": check_port(SERVERS["SSH"], CONFIG["ssh_port"])
    }

    return {
        "results": results,
        "duration": round(time.monotonic() - start, 2)
    }


if __name__ == "__main__":
    print(json.dumps(run_diagnostics(), indent=4))
