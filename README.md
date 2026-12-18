# SNA-18 — Network Intelligence Platform

## Project Overview

An explainable network diagnostic platform for
multi-server Linux environments.

The platform combines automated network probes,
evidence correlation, fault hypotheses and
information-gain-based diagnostic test ranking.

## Architecture

- Ubuntu Server 24.04 LTS
- Oracle VirtualBox
- Python and Flask
- SQLite database
- HTML, CSS and JavaScript
- Bash automation
- REST API
- HTTP Basic Authentication and RBAC

## Laboratory Infrastructure

| Server | IP | Service |
|---|---|---|
| sna-web | 192.168.50.10 | Apache HTTP |
| sna-dns | 192.168.50.20 | BIND9 DNS |
| sna-ssh | 192.168.50.30 | OpenSSH |

Internal network: SNA-NET
Subnet: 192.168.50.0/24

## Installation

    bash install.sh

See deployment/README.md for infrastructure setup.

## Start Application

    read -rsp "Admin password: " SNA_ADMIN_PASSWORD
    echo
    export SNA_ADMIN_PASSWORD

    read -rsp "Viewer password: " SNA_VIEWER_PASSWORD
    echo
    export SNA_VIEWER_PASSWORD

    venv/bin/python app.py

Dashboard: http://127.0.0.1:5000

Use SSH port forwarding for remote access.

## User Roles

- admin: View reports and execute diagnostics.
- viewer: Read-only dashboard and report access.

## REST API

- GET / : Dashboard
- POST /api/diagnose : Execute diagnostics
- GET /api/history : Historical reports
- GET /api/topology : Configured network topology

## Command-Line Interface

    venv/bin/python cli.py --mode basic
    venv/bin/python cli.py --mode full

Exit codes:

- 0: Healthy
- 1: Diagnostic issues detected
- 2: Execution error

## Administration and Automation

    bash scripts/system_audit.sh
    bash scripts/health_monitor.sh
    bash scripts/verify_deployment.sh

Optional scheduled monitoring:

    bash scripts/schedule_monitor.sh install
    bash scripts/schedule_monitor.sh status
    bash scripts/schedule_monitor.sh remove

Scheduled monitoring is disabled by default.

## Diagnostic Tools

ip, ss, ping, traceroute, tracepath, dig,
nslookup, tcpdump, ethtool, arp, nmap,
curl, mtr and lsof.

Packet capture requires administrator authorization:

    sudo bash capture_packets.sh

## Research Contribution

The diagnostic engine correlates connectivity,
service availability, DNS responses, TCP port
states, latency and packet-loss evidence.

Candidate tests are ranked using expected
information gain divided by estimated cost.

The ranking uses modeled probabilities and
deterministic binary test outcomes.

## Experimental Results

- Five controlled fault scenarios.
- 100% server/category localization on the
  five selected scenarios.
- Zero false alarms on two selected healthy reports.
- More specific explanations in two of five scenarios.
- Adaptive recommendations generated for all five.
- 44 automated tests passed across test runs.
- 9 authentication and authorization tests passed.
- 64 deployment verification checks passed.
- Four Cron management checks passed.

## Performance Benchmark

Five paired healthy-network trials:

| Metric | Basic | Full |
|---|---:|---:|
| Mean duration | 6.46 s | 23.66 s |
| Standard deviation | 0.23 s | 0.46 s |
| Mean network bytes | 1642.4 | 12349.6 |

The benchmark predates final adaptive integration.

## Reproducibility

    venv/bin/python -m unittest discover -v
    venv/bin/python evaluate_final.py
    venv/bin/python research_analysis.py

Experimental evidence is preserved in JSON,
CSV, text logs and the SQLite database.

See documentation/research_analysis.json.

## Limitations

- Small controlled laboratory sample.
- Fixed initial diagnostic probes.
- Adaptive tests are recommended, not automatically
  executed as a closed-loop diagnostic process.
- Modeled information gain and estimated test costs.
- Human administrator diagnosis was not fully timed.
- Manual baseline measures command execution only.
- No demonstrated reduction in diagnostic test count.
- Configured rather than discovered topology.
- Packet capture requires administrator privileges.
- Flask development server is for laboratory use.
- Fresh installation has not been fully tested.
- Network and DNS templates require manual review.

## Removal

Stop the application before running:

    bash uninstall.sh

Project files, database and logs are preserved.


## Final Supplementary Evaluation

- Five exception-handling tests passed.
- Two Web API error-handling tests passed.
- 44 automated tests passed across test runs.
- 64 deployment verification checks passed.
- Basic diagnostic probes: 6.
- Full diagnostic probe records: 30.
- Five fault scenarios correctly localized.
- Mean fault diagnostic duration: 26.3 seconds.
- Relevant adaptive recommendations: 5/5.
- Direct confirmation recommendations: 4/5.
- Manual Apache diagnostic commands: 2.288 seconds.
- Automated full diagnosis: 22.39 seconds.
- Apache successfully restored after the experiment.
- Routing and local firewall evidence collected.
- All three expected TCP service ports verified open.

### Remaining Limitations

- Manual comparison uses predefined commands,
  not a blinded human administrator experiment.
- Full automated diagnosis has a broader scope.
- Deployment automation is partial.
- Clean installation and removal remain untested.
- DNS deployment template requires syntax validation.
- Firewall evidence is limited to the WEB server.
- No controlled firewall-rule failure was performed.
- Adaptive recommendations do not automatically
  execute follow-up tests.
- Minimal root-cause sets are not formally guaranteed.

### Supplementary Evidence

- documentation/complete_evaluation.json
- documentation/manual_fault_comparison.json
- documentation/routing_firewall_evidence.txt
- documentation/final_deployment_validation.txt
- exception_test_results.txt
- api_error_test_results.txt
