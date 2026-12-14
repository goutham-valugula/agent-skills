---
name: auth-log-triage
description: Summarise SSH login activity from a Linux auth log, rank the sources worth a closer look, and separate routine internet noise from logins that need a human check. Use when reviewing a server's authentication logs, after a brute-force alert, or before deciding whether a login was legitimate.
---

# Auth log triage

Turn an exported Linux authentication log into a short, ranked view of who tried to log in over SSH, who succeeded, and what deserves a human check first. The result supports a decision; it does not prove a compromise or rule one out.

## Inputs

- An exported log covering a stated period: `/var/log/auth.log` (Debian, Ubuntu), `/var/log/secure` (RHEL family), or `journalctl -u ssh` / `-u sshd` output (prefer `-o short-iso` so timestamps carry the year and offset).
- The host's role, its expected admin users, the address ranges admins normally connect from (office, VPN, bastion), and the time zone of the log.
- Any alert or reason that started the review.

Logs contain usernames and IP addresses. Suggest the user trims unrelated services, and use `--mask` when the output will be shared. Never ask for passwords or keys.

## Workflow

1. **Confirm authority and period.** Review only logs from systems the user is responsible for. Note the first and last timestamp; say if the log is rotated and older files are missing.
2. **Run the summariser if Python is available.** `python scripts/auth_triage.py auth.log` groups `Failed`, `Invalid user`, `Accepted`, and max-attempts lines by source address and flags `success-after-fail`, `brute-force`, `spray`, `root-attempt`, and `password-login`. Thresholds are adjustable (`--threshold`, `--spray-users`). It never contacts an address or blocks anything. Without Python, follow the same grouping by hand on a smaller extract.
3. **Look at accepted logins first.** For every accepted login, ask whether the user, method, source range, and time are expected. An accepted login from an address that failed earlier, a password login on a host meant to be key-only, or a first-ever login from a new country or provider needs confirmation from the account owner.
4. **Put failures in proportion.** Thousands of failures from internet addresses against `root`, `admin` and dictionary names are normal background noise for an exposed SSH port. They matter mainly as a sign that password logins are reachable. Failures from *internal* addresses or against real staff usernames are more interesting.
5. **Correlate before concluding.** If an accepted login looks wrong, list the evidence still needed: the session's commands (`last`, shell history, sudo logs), new files or cron jobs, new `authorized_keys` entries, and outbound connections. Do not claim attacker intent from the auth log alone.
6. **Recommend proportionate next steps.** Typical: confirm with the user, rotate that account's credentials or keys, move to key-only logins (see ssh-hardening-review), restrict SSH to the VPN or bastion range, and add rate limiting such as fail2ban. If a compromise looks likely, switch to the incident-first-hour workflow and preserve evidence before cleaning anything.

## Output

1. Period covered, host role, total sources, failures and accepted logins.
2. **Review first:** each accepted login that is unexpected or followed failures, with the exact log lines' timestamps and the question for the account owner.
3. A ranked table of sources with counts, flags, and scope (internal or external).
4. What the log cannot show, and the smallest next steps.

## Boundaries

- Read-only. Do not block addresses, edit firewall rules, kill sessions, or lock accounts unless the user explicitly asks and has authority.
- Do not look up, contact, scan, or report third-party addresses on the user's behalf. Reputation lookups are the user's choice and may disclose their IPs to a service.
- Treat geolocation and "known bad" lists as hints, not proof.

## Example request

“Here's `/var/log/auth.log` from our web server for the last 7 days. Admins connect from 10.20.0.0/16 over VPN. Did anyone get in who shouldn't have? Mask the IPs in anything I forward.”

## Output shape

See [references/example-output.md](references/example-output.md). Every address and name in it is fictional.
