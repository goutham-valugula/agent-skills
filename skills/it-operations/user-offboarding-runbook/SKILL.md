---
name: user-offboarding-runbook
description: Build a complete, ordered offboarding checklist for a departing employee or contractor covering identity, devices, mail, files, shared credentials and third-party apps, so access ends on time and business data is kept. Use when someone is leaving, changing role, or a contractor engagement ends.
---

# User offboarding runbook

Help IT and HR end a person's access completely and on time while keeping the organisation's data. The output is a dated checklist with owners. This workflow does not disable accounts or move data itself.

## Inputs

- Departure type (resignation, contract end, role change, or involuntary exit), last working day and time, and the time zone.
- The person's role, manager, and the systems they used: identity provider (Microsoft 365 / Entra ID, Google Workspace, on-prem Active Directory), line-of-business apps (CRM, ERP, finance, HR), VPN and remote access, cloud consoles, code repositories, password manager, SaaS tools signed up with a work address, shared mailboxes, phone numbers, and physical access.
- Devices issued, and whether personal devices were enrolled in MDM.
- Legal or HR holds, and how long mail and files must be retained.

Use the person's role and system list only; do not collect reasons for leaving or personal details beyond what the checklist needs.

## Workflow

1. **Set the timing.** For an involuntary exit, access ends at the moment of notification, so prepare everything in advance and coordinate with HR. For a planned exit, ends at the agreed time on the last day.
2. **Before the last day:** inventory accounts and admin roles (check the identity provider's app assignments and sign-in logs for apps not on the list), identify data that must be kept and who will own it, transfer ownership of shared drives, calendars, CRM records and scheduled jobs, and find shared or service credentials the person knew.
3. **At cut-off, in this order:** disable sign-in (do not delete), revoke active sessions and refresh tokens, remove MFA methods and app passwords, remove from privileged roles and groups, disable VPN and remote-access accounts, revoke API tokens, SSH keys and personal access tokens, remove from the password manager, and disable physical access badges.
4. **Mail and files:** convert to a shared mailbox or set forwarding to the manager only if policy allows, set an auto-reply, apply any litigation hold, and transfer file ownership. Stop external sharing links created by the person if they are no longer needed.
5. **Shared secrets:** rotate any shared passwords, service-account credentials, Wi-Fi keys, alarm codes or API keys the person had access to.
6. **Devices:** collect hardware, wipe company data from enrolled personal devices (selective wipe), and record serial numbers returned.
7. **Licences and billing:** reclaim licences after the retention decision, and cancel subscriptions paid on the person's company card.
8. **Verify after 24 hours and after 30 days:** no successful sign-ins, no active sessions, no remaining group memberships, data ownership moved, and the account deleted or archived per policy.

## Output

A checklist grouped by timing (before, at cut-off, within 24 hours, within 30 days), each line with system, action, owner, due time, and a verification check. Add a short list of systems still unknown.

## Boundaries

Do not perform disablement, wipes, forwarding or deletions; those require the organisation's approval and the right admin access. Data retention, monitoring and forwarding rules vary by country and contract; the checklist flags these for HR or legal rather than deciding them.

## Example request

“A sales engineer leaves on Friday at 6 pm local time. They used Microsoft 365, our self-hosted CRM, the company VPN, a laptop, and a shared mailbox for a supplier portal. Give me the runbook with owners.”
