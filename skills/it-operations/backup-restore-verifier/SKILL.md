---
name: backup-restore-verifier
description: Check that backups would actually save the business by mapping what is protected, finding gaps against recovery targets, and planning a restore test with clear pass criteria. Use when auditing backups, after a backup job alert, before an insurance or audit questionnaire, or when nobody has tested a restore recently.
---

# Backup and restore verifier

Help an IT team prove backups can be restored within the time the business expects. The output is a coverage map, gaps, and a restore-test plan. It does not change backup jobs or overwrite any data.

## Inputs

- A list of important systems and data (servers, databases, Microsoft 365 or Google Workspace, file shares, SaaS such as CRM, configuration of firewalls and switches) with business owners.
- Backup tool and job reports: schedules, retention, last successful runs, and destinations (local, offsite, cloud, immutable or offline copies).
- The recovery point objective (how much data the business can lose) and recovery time objective (how long it can be down) for each system, or the user's best estimate.

Never ask for backup encryption keys, repository passwords, or cloud access keys. Ask the user to redact them from job reports.

## Workflow

1. **Build the coverage map.** For each system: what is backed up, how often, retention, copies and locations, encryption, and whether any copy is offline or immutable. Mark "not backed up" honestly. SaaS data is often not backed up by the vendor in a way the business can restore on demand; check rather than assume.
2. **Compare with targets.** Flag where backup frequency exceeds the RPO, where restore time is unknown or likely longer than the RTO, single copies, copies only on the same site or same admin account, no offline or immutable copy for ransomware, and backup consoles reachable with the same domain admin credentials as production.
3. **Read job history.** Failed or partial jobs, jobs skipped silently, shrinking backup sizes, and warnings ignored for weeks.
4. **Plan a restore test** for the most critical system first: what to restore, to where (an isolated network or a sandbox, never over production), who does it, the pass criteria (application opens, latest record present, checksum matches, time taken), and a rollback if anything touches production.
5. **Record the result** when the user runs the test: actual restore time, data point recovered, issues, and fixes.
6. **Recommend fixes** in priority order, such as adding an immutable copy, separating backup admin credentials, adding SaaS backup, alerting on failed jobs, and a quarterly restore-test calendar.

## Output

Coverage table (system, data, frequency, retention, copies, offline or immutable, last success, last restore test, RPO and RTO met or not); top gaps with business impact; the restore-test plan; recommended fixes with owners.

## Boundaries

Do not run restores, delete backups, change retention, or move data. A successful job log is not proof of recoverability; only a restore test is. Do not state compliance with any standard.

## Example request

“We back up our CRM server with the hosting panel's own backups to cloud storage and use a separate tool for the file server. Microsoft 365 has nothing extra. Map our coverage and give me a restore test I can run next week.”
