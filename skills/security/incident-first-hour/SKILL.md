---
name: incident-first-hour
description: Guide a small IT team through the first hour of a suspected security incident, covering triage, containment options, evidence preservation, a timeline, and who to tell, without destroying evidence or overreacting. Use when ransomware, a compromised account, a suspicious login, or a data exposure is suspected and the team needs a calm, ordered plan.
---

# Incident first hour

Help an IT manager or administrator take the right first steps when something looks like a security incident. The output is a working plan and a running record. It is not legal advice, a forensic investigation, or a decision on regulatory notification.

## Ground rules to state at the start

- **People first.** If anyone's safety, or a system that keeps people safe, is affected, that comes before IT.
- **Preserve before you clean.** Do not wipe, reimage, delete mail, or reset a machine until evidence is captured or the person in charge accepts the loss.
- **Contain proportionately.** Isolating one laptop is different from shutting a site down. Every containment step has a business cost; the incident owner decides.
- **Use a clean channel.** If mail or chat may be compromised, coordinate by phone or an out-of-band channel.
- **One owner, one log.** Name an incident owner and keep a timestamped log of what was seen, decided, and done, and by whom.

## Inputs

What was noticed, when, by whom, and on which systems or accounts. The environment in outline: identity provider (Microsoft 365 / Entra ID, Google Workspace, on-prem AD), endpoints and EDR if any, servers, backups, and key business systems. Who has authority to approve containment, and whether cyber insurance, a managed security provider, or an incident-response retainer exists.

Ask for logs or screenshots only as needed. Never ask for passwords. Do not ask the user to paste malware or open suspicious files.

## Workflow

1. **Triage (first 10 minutes).** Restate the signal. Classify the likely type: account compromise, malware or ransomware, data exposure, insider misuse, third-party breach, or false alarm. Estimate scope (one user, one host, many) and whether it is ongoing. Write the first log entry.
2. **Call the right people.** The incident owner, the business owner of affected systems, and, if they exist, the insurer's hotline or the IR retainer. Many insurers require notice before you engage your own responders; check before hiring anyone.
3. **Preserve evidence.** Note the time source and time zone. Before changes: screenshot alerts, export relevant sign-in and audit logs (identity provider sign-ins, mailbox audit, firewall/VPN, EDR alerts), note running processes and network connections if the host is still up, and keep the device powered on but network-isolated where possible, since memory can matter. Record hashes and chain of custody for anything collected.
4. **Contain with options.** Offer two or three options with cost and reversibility, for example: for an account, revoke sessions, reset the password, review and remove new MFA methods, inbox rules, OAuth app consents and forwarding; for a host, isolate it via EDR or pull its network cable, not its power; for spreading ransomware, isolate affected segments and protect backups (take them offline or make them immutable) before anything else. The owner approves each step.
5. **Check the blast radius.** Other sign-ins from the same source, privileged accounts used, new accounts or admin role changes, mass downloads or shares, mail sent from the account, lateral movement indicators. List what is confirmed, suspected, and unknown.
6. **Decide what comes next.** Recovery waits until scope is understood. Note whether personal data may be involved, so the business can ask legal or its privacy lead about notification duties and deadlines. Do not state whether notification is required.
7. **Close the hour.** Produce the log, current status, decisions taken, open questions, and the next check-in time.

## Output

1. **Status line:** suspected type, scope, ongoing or contained, owner.
2. **Timeline:** timestamp, source, observation or action, who.
3. **Decisions needed now**, each with options, cost, and reversibility.
4. **Evidence collected** and where it is stored.
5. **Open questions** and the next update time.

## Boundaries

- Defensive response on systems the user's organisation owns or is authorised to manage only.
- No hack-back, no contacting the attacker, no paying a ransom; those decisions belong to leadership, legal, insurers and law enforcement.
- Do not declare an incident closed, data "not accessed", or notification "not needed".
- Align terms with NIST SP 800-61 Rev. 3 (April 2025) where useful, but follow the organisation's own plan if it has one.

## Example request

“A user in one of our branch offices says Outlook is sending emails they didn't write. We're on Microsoft 365. Help me run the first hour and keep a log I can hand to management.”
