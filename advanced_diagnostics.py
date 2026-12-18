import subprocess
import re
import json
import os
import time

from diagnostics import CONFIG, SERVERS


def run_command(command, timeout=10):
    start = time.monotonic()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "LC_ALL": "C"}
        )

        return {
            "ok": result.returncode == 0,
            "evidence": (
                result.stdout.strip()
                or result.stderr.strip()
            ),
            "duration": round(
                time.monotonic() - start, 3
            )
        }

    except Exception as e:
        return {
            "ok": False,
            "evidence": str(e),
            "duration": round(
                time.monotonic() - start, 3
            )
        }


def latency_analysis(ip):
    result = run_command(
        ["ping", "-c", "3", "-W", "2", ip]
    )

    output = result["evidence"]

    loss = re.search(
        r"([\d.]+)% packet loss", output
    )

    rtt = re.search(
        r"=\s*([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)\s*ms",
        output
    )

    result["packet_loss"] = (
        float(loss.group(1)) if loss else None
    )

    result["average_latency"] = (
        float(rtt.group(2)) if rtt else None
    )

    result["minimum_latency"] = (
        float(rtt.group(1)) if rtt else None
    )

    result["maximum_latency"] = (
        float(rtt.group(3)) if rtt else None
    )

    result["latency_variation"] = (
        float(rtt.group(4)) if rtt else None
    )

    return result


def traceroute_analysis(ip):
    return run_command(
        ["traceroute", "-n", "-m", "5",
         "-q", "1", "-w", "1", ip],
        timeout=10
    )


def interface_analysis():
    return run_command(
        ["ip", "-br", "address"]
    )


def routing_analysis():
    return run_command(
        ["ip", "route"]
    )


def route_to_host(ip):
    return run_command(
        ["ip", "route", "get", ip]
    )


def dns_analysis():
    result = run_command([
        "dig",
        "@" + CONFIG["dns_ip"],
        CONFIG["dns_domain"],
        "A",
        "+time=2",
        "+tries=1"
    ])

    output = result["evidence"]

    match = re.search(
        r"status:\s*([A-Z]+)", output
    )

    result["dns_status"] = (
        match.group(1) if match else "UNKNOWN"
    )

    addresses = re.findall(
        r"^\S+\s+\d+\s+IN\s+A\s+(\S+)",
        output,
        re.MULTILINE
    )

    result["resolved_addresses"] = addresses

    result["resolution_ok"] = (
        result["ok"]
        and result["dns_status"] == "NOERROR"
        and CONFIG["web_ip"] in addresses
    )

    return result


def port_analysis(ip, port):
    result = run_command([
        "nmap",
        "-n",
        "-sT",
        "-Pn",
        "-p", str(port),
        "--host-timeout", "8s",
        ip
    ], timeout=12)

    match = re.search(
        rf"^{port}/tcp\s+(\S+)",
        result["evidence"],
        re.MULTILINE
    )

    result["port_state"] = (
        match.group(1)
        if result["ok"] and match
        else "unknown"
    )

    result["port_open"] = (
        result["port_state"] == "open"
    )

    return result


def listening_services():
    return run_command(
        ["ss", "-tuln"]
    )


def neighbor_analysis():
    return run_command(
        ["ip", "neigh"]
    )


def run_advanced_diagnostics():
    start = time.monotonic()

    report = {
        "latency": {},
        "traceroute": {},
        "host_routes": {},
        "ports": {},
        "interfaces": interface_analysis(),
        "routing": routing_analysis(),
        "dns_details": dns_analysis(),
        "listening_services": listening_services()
    }

    for name, ip in SERVERS.items():
        report["latency"][name] = (
            latency_analysis(ip)
        )

        report["traceroute"][name] = (
            traceroute_analysis(ip)
        )

        report["host_routes"][name] = (
            route_to_host(ip)
        )

    report["ports"]["WEB"] = port_analysis(
        SERVERS["WEB"], CONFIG["http_port"]
    )

    report["ports"]["DNS_TCP"] = port_analysis(
        SERVERS["DNS"], 53
    )

    report["ports"]["SSH"] = port_analysis(
        SERVERS["SSH"], CONFIG["ssh_port"]
    )

    report["neighbors"] = neighbor_analysis()

    from extended_diagnostics import run_extended_diagnostics
    report["extended"] = run_extended_diagnostics()

    report["duration"] = round(
        time.monotonic() - start, 2
    )

    return report


if __name__ == "__main__":
    print(json.dumps(
        run_advanced_diagnostics(),
        indent=4
    ))