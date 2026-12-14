---
name: network-outage-triage
description: Work through a network or connectivity problem layer by layer using read-only tests, pin down where it breaks, and say who can fix it, whether a local fault, the ISP, DNS, a VPN tunnel, or an application. Use when a site, user, or service cannot connect, internet is slow, or a VPN tunnel keeps dropping.
---

# Network outage triage

Help an administrator find where a connectivity problem sits, quickly and without making it worse. The output is a located fault with evidence and the next action or the right party to escalate to.

## Inputs

What fails (a site, a user, an application), since when, and what changed. A simple map: the client, local switch and Wi-Fi, firewall or router, internet link or VPN, and the destination. Then output from read-only tests the user runs:

- `ping` and `traceroute` / `tracert` / `mtr` to the gateway, a public resolver, and the destination
- `nslookup` / `dig` for the affected name against the local and a public resolver
- `curl -v` or `Test-NetConnection HOST -Port 443` for the application port
- Interface status and error counters, VPN tunnel status and logs from the firewall
- The ISP's status page or ticket, if any

Ask the user to mask public IP addresses, customer names and pre-shared keys before sharing.

## Workflow

1. **Scope it.** One user, one site, everyone, or one application? Working from another site or a phone hotspot? Scope usually halves the search.
2. **Walk the layers from the client outward:** link and Wi-Fi (cable, port, signal), IP configuration (address, gateway, DHCP lease, duplicate IP), gateway reachability, DNS resolution, internet reachability by IP, the application port, then the application itself (TLS errors, authentication, server load).
3. **Read each result against the previous one.** Reaching 1.1.1.1 by IP but not resolving names points to DNS. Reaching the server by ping but not port 443 points to a firewall rule or the service. Packet loss starting at a specific traceroute hop and continuing to the end points at that hop's network; loss at one middle hop only is often just ICMP rate limiting.
4. **For VPN tunnels:** check phase 1 and phase 2 status, mismatched proposals after a firmware or peer change, expired certificates, overlapping subnets, MTU and fragmentation (test with `ping -M do -s 1400` or `ping -f -l 1400`), and dead-peer detection.
5. **Propose one change at a time** with rollback, and ask before any change on production firewalls, routers or switches, or during business hours.
6. **Escalate with evidence.** For an ISP or vendor ticket, give times, affected circuits, tests run, and results, so they cannot send it back.

## Output

Scope; a layer-by-layer table of test, result and conclusion; the located fault with confidence; the next safe action or the escalation message draft; and what to monitor so it is caught earlier next time.

## Boundaries

Read-only tests on networks the user is responsible for. No port scanning of third-party networks. Do not change device configuration without explicit approval.

## Example request

“Our branch office can reach the internet but not the CRM at head office over the site-to-site VPN since last night's firewall update. Here are ping, traceroute and the tunnel status. Where is it broken?”
