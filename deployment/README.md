# Infrastructure Deployment

## Prerequisites

- Three Ubuntu Server virtual machines.
- VirtualBox NAT adapter.
- Internal network named SNA-NET.
- Administrator workstation.

## Service Provisioning

Run the appropriate command on each VM:

    sudo bash provision.sh web
    sudo bash provision.sh dns
    sudo bash provision.sh ssh

Run only the command matching the server role.

## Network Configuration

The netplan directory contains reference configurations
for all three servers.

Verify interface names and existing configurations
before installation. Back up existing Netplan files.
Apply changes from the VirtualBox console.

## DNS Configuration

The dns directory contains the BIND9 zone declaration
and forward zone file.

Merge the zone declaration into the existing BIND
configuration instead of overwriting unrelated zones.

Validate using:

    sudo named-checkconf
    sudo named-checkzone sna.test /etc/bind/db.sna.test

## Application Installation

    bash install.sh

## Deployment Verification

    bash scripts/verify_deployment.sh

## Removal

Stop the application and run:

    bash uninstall.sh

Project files, database and logs are preserved.

## Limitations

Service provisioning is automated.
Network and DNS templates require administrator review.
Fresh installation on a clean VM has not been tested.
