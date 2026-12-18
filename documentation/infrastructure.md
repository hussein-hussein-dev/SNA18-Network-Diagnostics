# SNA-18 Laboratory Infrastructure

## Virtualization Environment

- Hypervisor: Oracle VirtualBox
- Operating System: Ubuntu Server 24.04 LTS
- Administrator Workstation: Windows
- Administration: VS Code Remote SSH
- Internal Network: SNA-NET
- Subnet: 192.168.50.0/24

## IP Address and Service Plan

| Server | IP Address | Role | Port |
|---|---|---|---|
| sna-web | 192.168.50.10 | Apache HTTP | 80 |
| sna-dns | 192.168.50.20 | BIND9 DNS | 53 |
| sna-ssh | 192.168.50.30 | OpenSSH | 22 |

## Network Architecture

Each VM uses two network adapters:

- Adapter 1: NAT for external connectivity.
- Adapter 2: Internal Network SNA-NET.

## Application Architecture

- Python diagnostic engine
- Flask web dashboard
- REST API
- SQLite persistent storage
- Command-line interface
- Role-based access control
- Bash administration scripts
- Adaptive diagnostic test ranking

## Administrator Access

The application runs on localhost port 5000.
Remote access uses SSH port forwarding.

## Deployment Scope

The provisioning script installs and enables
role-specific services. Network addressing and
DNS zone configuration require separate setup.

