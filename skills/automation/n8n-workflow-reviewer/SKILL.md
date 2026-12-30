---
name: n8n-workflow-reviewer
description: Review exported n8n workflows for hardcoded secrets, unauthenticated webhooks, shell or risky code nodes, missing error handling, retries and timeouts, and pinned data before they go to production or are shared. Use when hardening an n8n instance, handing workflows to a client, publishing a template, or after an automation failed silently.
---

# n8n workflow reviewer

Help an automation builder find the problems that make n8n workflows leak secrets, accept requests from anyone, or fail without anyone noticing. The output is a findings table and a fix list. Nothing in n8n is changed.

## Inputs

- One or more exported workflow JSON files (editor **Download**, or `n8n export:workflow --id=ID --output=wf.json`; `--all` exports a list).
- What each workflow is for, what triggers it, and what it can change (CRM records, emails, files, payments).
- Whether the instance is self-hosted or cloud, and whether it is reachable from the internet.

Exports can contain pasted secrets and pinned sample data. Treat the file as sensitive; the script masks secrets in its output, and you should never repeat a full secret back.

## Workflow

1. **Run the checker if Python is available.** `python scripts/n8n_lint.py wf.json` (or several files) reports, by severity: hardcoded secrets in parameters or typed headers, webhooks or form triggers without authentication, Execute Command and SSH nodes, Code nodes that spawn processes or use `eval`, HTTP Request nodes with TLS verification off or no retry or timeout, errors set to continue silently, disabled and orphan nodes, no error workflow, and pinned data in the export. `--fail-on high` makes it usable in CI. Without Python, check the same things in the JSON by hand.
2. **Confirm each high finding in context.** A webhook without n8n authentication may be acceptable if the next node verifies a signature (for example a Stripe or GitHub signature header); say so rather than flag it blindly. An Execute Command node fed by a trigger's input is a remote command execution risk; one with a fixed command is lower risk.
3. **Treat exposed secrets as compromised.** If a real key appears in plain text in an export, recommend rotating it, not only moving it into a credential.
4. **Check the failure path.** Every production workflow should have an error workflow that alerts a person, and calls to external APIs should retry with backoff and time out. Note where items can be lost silently (`Continue (using regular output)` with no later check).
5. **Check data handling.** Pinned data, execution data retention, and personal data passed to AI or third-party nodes should match the organisation's policy.
6. **Write the fix list**, ordered by risk, each with the exact node and setting to change.

## Output

1. One line: workflows reviewed and counts by severity.
2. The findings table (severity, workflow, node, check, detail, suggested fix), with secrets masked.
3. Context notes where a finding is acceptable and why.
4. The ordered fix list, including any secrets to rotate.

## Boundaries

Static review of exported files only. Do not call the n8n API, activate or run workflows, or send test requests to webhooks. A clean result does not prove a workflow is secure or correct.

## Example request

“Here are the exports of our lead-intake and invoice-reminder workflows before I hand them over to a client. Check for secrets, open webhooks, and anything that could fail silently.”

## Output shape

See [references/example-output.md](references/example-output.md). The workflow and values are fictional.
