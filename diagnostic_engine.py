from test_selector import rank_tests

SERVICE_RULES = [
    ("WEB_PING", "HTTP", "WEB", "apache2", 80),
    ("DNS_PING", "DNS", "DNS", "named", 53),
    ("SSH_PING", "SSH", "SSH", "ssh", 22)
]


def analyze(results, advanced=None):
    issues = []
    advanced = advanced or {}

    for ping, service, server, process, port in SERVICE_RULES:

        ping_ok = results[ping]["ok"]
        service_ok = results[service]["ok"]

        evidence = {
            "ping": results[ping]["evidence"],
            "service": results[service]["evidence"]
        }

        if not ping_ok and not service_ok:

            issue = {
                "server": server,
                "severity": "CRITICAL",
                "category": "CONNECTIVITY",
                "cause": "Possible host or network failure",
                "explanation": (
                    "Both ICMP and service checks failed."
                ),
                "recommendation": (
                    "Verify VM status, IP address "
                    "and network adapter."
                ),
                "next_best_test": (
                    "Inspect host route and neighbor table."
                ),
                "evidence": evidence
            }

        elif ping_ok and not service_ok:

            issue = {
                "server": server,
                "severity": "HIGH",
                "category": "SERVICE",
                "cause": "Possible service or firewall failure",
                "explanation": (
                    "Host responds to ICMP but "
                    "the expected service failed."
                ),
                "recommendation": (
                    f"On {server}, run: "
                    f"systemctl status {process}"
                ),
                "next_best_test": (
                    f"Check service logs and port {port}."
                ),
                "evidence": evidence
            }

        elif not ping_ok and service_ok:

            issue = {
                "server": server,
                "severity": "MEDIUM",
                "category": "ICMP",
                "cause": "Possible ICMP filtering",
                "explanation": (
                    "Service is reachable despite "
                    "failed ICMP requests."
                ),
                "recommendation": (
                    "Inspect ICMP firewall rules."
                ),
                "next_best_test": (
                    "Repeat ICMP and TCP connectivity tests."
                ),
                "evidence": evidence
            }

        else:
            continue

        port_key = "DNS_TCP" if server == "DNS" else server

        port_result = advanced.get(
            "ports", {}
        ).get(port_key, {})

        state = port_result.get("port_state", "unknown")

        dns_result = advanced.get("dns_details", {})

        if issue["category"] == "SERVICE":

            if port_result:
                evidence["port_state"] = state
                evidence["port_scan"] = port_result.get(
                    "evidence", ""
                )

            if server == "DNS" and dns_result.get(
                "dns_status"
            ) in ("NXDOMAIN", "SERVFAIL", "REFUSED"):

                status = dns_result["dns_status"]

                issue["cause"] = (
                    f"DNS resolution failure: {status}"
                )

                issue["explanation"] = (
                    f"DNS server returned {status}."
                )

                issue["next_best_test"] = (
                    "Inspect DNS zone, configuration and logs."
                )

                evidence["dns_details"] = dns_result.get(
                    "evidence", ""
                )

            elif server == "DNS" and dns_result.get(
                "dns_status"
            ) == "NOERROR" and dns_result.get(
                "resolution_ok"
            ) is False:

                issue["cause"] = (
                    "Missing or unexpected DNS address"
                )

                issue["next_best_test"] = (
                    "Verify the configured DNS A record."
                )

            elif state == "closed" and server != "DNS":

                issue["cause"] = (
                    "Possible stopped service or rejected connection"
                )

                issue["explanation"] = (
                    "Host responds to ICMP but "
                    "the expected TCP port is closed."
                )

                issue["next_best_test"] = (
                    f"On {server}, check systemctl status "
                    f"{process} and ss -tuln."
                )

            elif state == "filtered" and server != "DNS":

                issue["cause"] = (
                    "Possible firewall or network filtering"
                )

                issue["explanation"] = (
                    "Host responds to ICMP but "
                    "Nmap reports a filtered TCP port."
                )

                issue["next_best_test"] = (
                    "Inspect firewall rules and packet capture."
                )

            elif state == "open" and server != "DNS":

                issue["cause"] = (
                    "Possible application-level failure "
                    "or inconsistent probe results"
                )

                issue["next_best_test"] = (
                    "Inspect application logs and repeat "
                    "the service-specific test."
                )

        issues.append(issue)

    for server, metrics in advanced.get(
        "latency", {}
    ).items():

        loss = metrics.get("packet_loss")
        latency = metrics.get("average_latency")

        if loss is not None and 0 < loss < 100:

            issues.append({
                "server": server,
                "severity": "MEDIUM",
                "category": "PACKET_LOSS",
                "cause": "Partial packet loss detected",
                "explanation": f"Packet loss: {loss}%",
                "recommendation": (
                    "Inspect interface errors and congestion."
                ),
                "next_best_test": (
                    "Run a longer ping test and inspect MTR."
                ),
                "evidence": metrics
            })

        if latency is not None and latency > 50:

            issues.append({
                "server": server,
                "severity": "MEDIUM",
                "category": "LATENCY",
                "cause": "High laboratory network latency",
                "explanation": (
                    f"Average latency: {latency} ms"
                ),
                "recommendation": (
                    "Check VM resource usage and congestion."
                ),
                "next_best_test": (
                    "Repeat latency measurements and traceroute."
                ),
                "evidence": metrics
            })

    priority = {
        "CRITICAL": 0,
        "HIGH": 1,
        "MEDIUM": 2,
        "LOW": 3
    }

    issues.sort(
        key=lambda x: priority.get(x["severity"], 4)
    )

    for issue in issues:
        category = issue["category"]
        remaining = None
        state = issue["evidence"].get("port_state")

        if category == "SERVICE" and issue["server"] != "DNS":

            if state == "open":
                remaining = [
                    "Firewall filtering",
                    "Application failure"
                ]

            elif state == "closed":
                remaining = [
                    "Stopped service",
                    "Firewall filtering"
                ]

        ranked = rank_tests(
            category,
            remaining_causes=remaining
        )

        issue["remaining_causes"] = remaining

        issue["ranked_tests"] = ranked

        if ranked:
            issue["recommended_test"] = ranked[0]

    return issues