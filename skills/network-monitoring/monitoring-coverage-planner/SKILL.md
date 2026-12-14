---
name: monitoring-coverage-planner
description: Design or review monitoring for a small or multi-site IT estate, deciding what to watch, which thresholds to alert on, who gets paged, and which tool fits, so outages are noticed before users call. Use when setting up monitoring, choosing a monitoring tool, or cutting alert noise from an existing setup.
---

# Monitoring coverage planner

Help an IT manager build monitoring that catches real problems early without flooding people with alerts. The output is a coverage plan and an alert policy. It does not install agents or change any device.

## Inputs

- Sites and how they connect (internet links, VPNs, SD-WAN), core network devices, servers and VMs, cloud services, and the business applications that matter most, with owners and business hours.
- Current tools, if any, and what is already monitored. Common choices include Zabbix, Prometheus with Grafana and Alertmanager, LibreNMS, Uptime Kuma, Netdata, Wazuh for security events, and the cloud provider's own monitoring.
- Team size, on-call arrangements, budget, and where alerts should go (email, Teams, Slack, Telegram, SMS, an n8n or webhook flow).

Never ask for SNMP community strings, API keys or passwords; the plan names where they are needed, not their values.

## Workflow

1. **Start from user-visible services.** List the five to ten services the business would notice first (mail, CRM, file shares, VPN, internet at each site, telephony, the website). For each, define a synthetic check that tests it the way a user does (HTTP response and content, login page, DNS resolution, TLS certificate expiry).
2. **Add the layers under each service:** internet links and VPN tunnels (reachability, latency, packet loss), core switches and firewalls (up, interface errors, CPU, high-availability state), servers (CPU, memory, disk space and inodes, service status), and dependencies such as DNS, DHCP, NTP, identity provider, and backups.
3. **Write the alert policy.** For each check: warning and critical thresholds, how long a condition must last before alerting (to avoid flapping), severity, who is notified, and in which hours. Page people only for things that need action now; send the rest to a daily digest.
4. **Plan for the monitor failing.** Monitor the monitoring server from outside, and send a heartbeat so silence is noticed.
5. **Choose or fit the tool.** Compare two or three options against the estate size, skills, budget, and data location. Prefer what the team can run well over feature lists.
6. **For an existing setup,** read the last month of alerts and rank them by count. Propose fixes for the noisiest: raise thresholds with evidence, add duration, group related alerts, delete checks nobody acts on.

## Output

A service map; a coverage table (check, target, method, interval, warning, critical, duration, severity, recipient); the escalation path; a short tool recommendation with trade-offs; and a phased rollout, starting with the top five services.

## Boundaries

Planning only. Do not scan networks, log in to devices, or install software. Do not quote prices without a current source. Monitor only systems the organisation owns or is authorised to monitor.

## Example request

“We have four offices in three countries linked by site-to-site VPN, a cloud-hosted CRM server, Microsoft 365, and five IT staff. Nothing is monitored except the cloud provider's uptime check. Plan what we should monitor first and with which open-source tool.”
