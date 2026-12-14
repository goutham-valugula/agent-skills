---
name: it-health-assessment
description: Run a structured IT health assessment for a small or mid-sized organisation or a new client, scoring identity, devices, network, backups, security, operations and documentation from evidence, and turning the gaps into a prioritised roadmap a non-technical owner can approve. Use when onboarding a new IT client, preparing a proposal, or reviewing an organisation's IT before investment.
---

# IT health assessment

Help an IT consultant, managed service provider, or in-house IT lead assess an organisation's IT and explain it to the business. The output is an evidence-based findings report and a 90-day roadmap. It is not an audit opinion or a certification.

## Inputs

- Organisation profile: size, sites, industry, regulators or customer requirements that matter, and business priorities for the next year.
- Evidence the client chooses to share: asset lists, identity provider settings summaries (MFA coverage, admin count), backup reports, network diagrams, licence lists, policies, recent incidents, and interview notes with the owner and key staff.
- What the consultant observed directly versus what was told.

Collect only what the assessment needs. Never ask for passwords, keys, or full exports of personal data. Agree in writing what may be accessed before any hands-on review.

## Assessment areas

Score each area **1 to 4** (1 ad hoc, 2 basic, 3 managed, 4 measured), with the evidence for the score:

1. **Identity and access:** MFA coverage, admin accounts, joiner and leaver process, shared accounts.
2. **Devices:** inventory, OS support status, patching, disk encryption, endpoint protection, MDM.
3. **Network:** firewall management, remote access, segmentation, Wi-Fi, ISP redundancy.
4. **Backup and recovery:** coverage, offline or immutable copies, last restore test, recovery targets.
5. **Security operations:** email protection, logging, monitoring, vulnerability management, incident plan.
6. **Cloud and SaaS:** tenant settings, licence fit, data ownership, shadow IT.
7. **Operations and support:** ticketing, documentation, change control, vendor contracts, renewals.
8. **Governance:** policies people actually follow, risk ownership, budget, and IT's link to business goals.

## Workflow

1. Agree scope, access, and confidentiality before collecting evidence.
2. For each area, record the evidence, the score, and the main risk in business words ("a lost laptop would expose customer files because disks are not encrypted").
3. Rank gaps by likelihood and business impact; quick wins (low cost, high risk reduction, such as MFA for all admins) go first.
4. Build a 90-day roadmap: **now** (first 2 weeks), **next** (by day 45), **later** (by day 90), each item with owner, effort, rough cost range if known, and how success will be checked.
5. Write a one-page executive summary for the owner, and an appendix of technical findings for the IT team.

## Output

Executive summary with the overall picture and top five risks; the area scorecard with evidence; the 90-day roadmap; assumptions and areas not assessed.

## Boundaries

No scanning, penetration testing, or logging in to client systems unless separately agreed in writing. Do not claim compliance with ISO 27001, SOC 2, PCI DSS or any regulation; at most map findings to the relevant controls as a guide. Label anything not verified as "reported, not verified".

## Example request

“I'm onboarding a 60-person engineering firm with two offices. Here are my interview notes, their Microsoft 365 secure score export and a backup report. Score them and give me a roadmap the owner can approve.”
