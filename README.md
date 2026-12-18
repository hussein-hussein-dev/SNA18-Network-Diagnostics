# SNA-18 | Network Intelligence Platform

### Explainable Network Diagnostics & Adaptive Test Selection

An academic network intelligence platform designed to automate
network diagnostics, correlate technical evidence, identify likely
fault causes, and recommend the most informative diagnostic tests
across multi-server Linux environments.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04-E95420?logo=ubuntu&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-Automation-4EAA25?logo=gnubash&logoColor=white)
![REST API](https://img.shields.io/badge/REST-API-blue)

---

## Project Highlights

| Metric | Result |
|---|---:|
| Controlled fault scenarios | 5 |
| Correct server/category localization | 5/5 |
| Relevant adaptive recommendations | 5/5 |
| Direct confirmation recommendations | 4/5 |
| Automated tests passed across test runs | 44 |
| Deployment verification checks passed | 64 |
| Mean fault diagnostic duration | 26.3 s |

Results were obtained in a controlled laboratory environment
and should not be generalized to production networks.

## Key Features

- Interactive network monitoring dashboard.
- Automated basic and advanced network diagnostics.
- Configured network topology visualization.
- Latency and packet-loss analysis.
- DNS, HTTP and SSH service monitoring.
- Explainable fault identification.
- Information-gain-based diagnostic test ranking.
- Historical diagnostic reports.
- REST API and command-line interface.
- Role-based access control.
- Structured logging and exception handling.
- Bash automation and scheduled health monitoring.
- Automated testing and deployment verification.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Operating System | Ubuntu Server 24.04 LTS |
| Virtualization | Oracle VirtualBox |
| Networking | TCP/IP, DNS, HTTP, SSH |
| Services | Apache2, BIND9, OpenSSH |
| Automation | Bash, Cron |
| Security | HTTP Basic Authentication, RBAC |
| API | REST, JSON |
| Testing | Python unittest |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Administrator / Viewer] --> B[Web Dashboard]
    B --> C[Flask REST API]
    D[Command-Line Interface] --> E[Diagnostic Probes]
    C --> E
    E --> F[WEB Server]
    E --> G[DNS Server]
    E --> H[SSH Server]
    E --> I[Diagnostic Engine]
    I --> J[Adaptive Test Ranking]
    I --> K[Diagnostic Report]
    J --> K
    K --> L[SQLite History - Web API]
    K --> M[Dashboard / CLI Output]
```

## Laboratory Infrastructure

The platform was developed and evaluated using three Ubuntu
virtual machines connected through an isolated internal network.

| Server | IP Address | Service |
|---|---|---|
| sna-web | 192.168.50.10 | Apache HTTP |
| sna-dns | 192.168.50.20 | BIND9 DNS |
| sna-ssh | 192.168.50.30 | OpenSSH |

- Internal network: SNA-NET
- Subnet: 192.168.50.0/24
- DNS domain: sna.test

These addresses belong to the configured laboratory environment.

## Diagnostic Tools

The platform integrates Linux networking and troubleshooting tools:

| Category | Tools |
|---|---|
| Connectivity | ping, traceroute, tracepath, mtr |
| Network configuration | ip, ethtool, arp |
| DNS analysis | dig, nslookup |
| Port and service analysis | ss, nmap, lsof |
| HTTP verification | curl |
| Packet analysis | tcpdump |

Packet capture requires explicit administrator authorization.

## Research Contribution

Traditional diagnostic workflows often require administrators
to manually execute multiple commands and interpret their results.

SNA-18 combines:

1. Automated evidence collection.
2. Correlation of diagnostic results.
3. Explainable fault hypotheses.
4. Adaptive diagnostic test recommendations.

Candidate tests are ranked using:

**Diagnostic Score = Expected Information Gain / Estimated Cost**

The ranking uses modeled probabilities and deterministic binary
test outcomes to prioritize informative follow-up tests.

Adaptive tests are recommended rather than automatically executed.

## Experimental Evaluation

Five controlled fault scenarios were evaluated:

| Scenario | Localization |
|---|---|
| Apache HTTP service failure | Correct |
| BIND9 DNS service failure | Correct |
| OpenSSH service failure | Correct |
| SSH server network disconnection | Correct |
| ICMP echo suppression | Correct |

Additional findings:

- Zero false alarms on two selected healthy reports.
- More specific explanations in two of five fault scenarios.
- Six basic diagnostic probes.
- Thirty full diagnostic probe records.
- Nine authentication and authorization tests passed.
- Five exception-handling tests passed.
- Two Web API error-handling tests passed.
- Four Cron management checks passed.

The security and error-handling tests are included in the
reported total of 44 automated tests.

### Performance Benchmark

Five paired healthy-network trials:

| Metric | Basic | Full |
|---|---:|---:|
| Mean duration | 6.46 s | 23.66 s |
| Standard deviation | 0.23 s | 0.46 s |
| Mean network bytes | 1642.4 | 12349.6 |

The benchmark predates final adaptive integration.

### Manual vs Automated Diagnosis

| Method | Duration |
|---|---:|
| Predefined manual Apache diagnostic commands | 2.288 s |
| Automated full diagnosis | 22.39 s |

This comparison represents a single controlled trial.
The automated diagnosis covers a broader diagnostic scope.
Human reasoning time was not measured.

## Repository Structure

```text
SNA18-Network-Diagnostics/
├── app.py
├── auth.py
├── cli.py
├── config.json
├── diagnostics.py
├── advanced_diagnostics.py
├── extended_diagnostics.py
├── diagnostic_engine.py
├── test_selector.py
├── benchmark.py
├── requirements.txt
├── install.sh
├── uninstall.sh
├── provision.sh
├── capture_packets.sh
├── deployment/
├── documentation/
├── scripts/
├── templates/
└── test_*.py
```

## Installation

### Prerequisites

- Ubuntu Server 24.04 LTS.
- Python 3.
- Administrator privileges for dependency installation.
- Configured laboratory network and target services.

Review the infrastructure configuration in
[deployment/README.md](deployment/README.md)
before installing.

```bash
bash install.sh
```

### Start the Application

Configure authentication credentials using environment variables:

```bash
read -rsp "Admin password: " SNA_ADMIN_PASSWORD
echo
export SNA_ADMIN_PASSWORD

read -rsp "Viewer password: " SNA_VIEWER_PASSWORD
echo
export SNA_VIEWER_PASSWORD

venv/bin/python app.py
```

Dashboard:

```text
http://127.0.0.1:5000
```

Use SSH port forwarding for remote access.

## Authentication and User Roles

| Role | Permissions |
|---|---|
| Admin | View reports and execute diagnostics |
| Viewer | Read-only dashboard and report access |

Authentication credentials are supplied through environment
variables rather than stored in the source code.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Web dashboard |
| POST | `/api/diagnose` | Execute diagnostics |
| GET | `/api/history` | Retrieve historical reports |
| GET | `/api/topology` | Retrieve configured topology |

## Command-Line Interface

```bash
venv/bin/python cli.py --mode basic
venv/bin/python cli.py --mode full
```

| Exit Code | Meaning |
|---|---|
| 0 | Healthy |
| 1 | Diagnostic issues detected |
| 2 | Execution error |

## System Administration and Automation

```bash
bash scripts/system_audit.sh
bash scripts/health_monitor.sh
bash scripts/verify_deployment.sh
```

Optional scheduled monitoring:

```bash
bash scripts/schedule_monitor.sh install
bash scripts/schedule_monitor.sh status
bash scripts/schedule_monitor.sh remove
```

Scheduled monitoring is disabled by default.

Authorized packet capture:

```bash
sudo bash capture_packets.sh
```

## Testing and Reproducibility

Run automated tests in the configured laboratory environment:

```bash
venv/bin/python -m unittest discover -v
```

Selected evaluation summaries and research scripts are included
in this repository.

Additional experimental evidence, runtime databases, raw logs
and selected diagnostic reports are retained outside GitHub
for privacy and security reasons.

Historical evaluation scripts require the original experimental
data. The repository alone does not reproduce every reported
historical result.

See:

- [Complete evaluation](documentation/complete_evaluation.json)
- [Infrastructure documentation](documentation/infrastructure.md)
- [Performance benchmark](final_benchmark.json)

## Limitations

- Small controlled laboratory sample.
- Fixed initial diagnostic probes.
- Adaptive recommendations are not automatically executed.
- Modeled information gain and estimated test costs.
- Minimal root-cause sets are not formally guaranteed.
- No demonstrated reduction in diagnostic test count.
- Manual comparison does not measure complete human diagnosis.
- Configured rather than automatically discovered topology.
- Packet capture requires administrator privileges.
- Deployment automation is partial.
- Clean installation and removal remain untested.
- DNS deployment templates require syntax validation.
- Firewall evidence is limited to the WEB server.
- No controlled firewall-rule failure was performed.
- Flask development server is intended for laboratory use.

## Removal

Stop the application before running:

```bash
bash uninstall.sh
```

Project files, database and logs are preserved.

## Future Improvements

- Closed-loop adaptive diagnostic execution.
- Automatic network topology discovery.
- Larger experimental datasets.
- Production-ready deployment.
- Expanded firewall and routing failure scenarios.
- Continuous integration and automated test pipelines.
- Advanced monitoring and alerting.

## Author

**Hussein Ali Hussein**

Management Information Systems (MIS) Master's Student  
Lebanese University

Technical interests:

- Software Development
- Information Systems
- Linux System Administration
- Network Diagnostics
- IT Infrastructure and Automation

[GitHub Profile](https://github.com/hussein-hussein-dev)

---

Developed as an academic project combining software engineering,
network administration, automation and applied research.
---

## Dashboard Preview

Real screenshots captured from the running SNA-18 platform.

### 1. Infrastructure Overview

![Overview](screenshots/01-overview.png)

### 2. Network Topology

![Topology](screenshots/02-topology.png)

### 3. Network Performance

![Performance](screenshots/03-performance.png)

### 4. Diagnostic Results

![Diagnostics](screenshots/04-diagnostics.png)

### 5. Explainable Diagnostic Engine

![Diagnostic Engine](screenshots/05-engine.png)

### 6. Diagnostic History

![History](screenshots/06-history.png)

