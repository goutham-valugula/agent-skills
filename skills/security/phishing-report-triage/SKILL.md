---
name: phishing-report-triage
description: Assess an email a staff member reported as suspicious, using its headers, links and context, and produce a verdict with evidence, the reply to the reporter, and any cleanup steps for the IT team. Use when a user forwards a possible phishing, invoice-fraud or impersonation email to IT.
---

# Phishing report triage

Help an IT or security person decide what to do with a reported email. The output is a verdict with evidence, a short reply to the reporter, and response steps. Nothing is deleted, blocked or sent by this workflow.

## Inputs

- The email **as an attachment or with full headers** (`.eml` or "show original"), not a screenshot or plain forward, which loses the headers.
- Who reported it, who else received it, and whether anyone clicked, replied, opened an attachment or entered credentials.
- The organisation's own mail domains and key suppliers, so look-alike domains stand out.

Do not open attachments, follow links, or submit the sample to online scanners unless the user chooses to and their policy allows it; uploading can disclose the message to third parties.

## Workflow

1. **Read the authentication results.** From `Authentication-Results` and `Received-SPF`, record SPF, DKIM and DMARC outcomes and which domains they align to. A pass shows the mail really came from that domain; it does not show the domain is trustworthy.
2. **Compare identities.** Display name versus `From` address versus `Reply-To` and `Return-Path`. Note look-alike domains (character swaps, extra words, different top-level domain) and first-contact senders.
3. **Inspect links and attachments as text.** List each link's visible text and real destination, without visiting it. Flag credential-collection pages, file-share lures, URL shorteners, and attachments with macros, HTML, ISO, or archive types.
4. **Weigh the request.** Urgency, secrecy, changes to bank details or payment instructions, gift cards, MFA prompts and password expiry notices are strong signals. A request to change who gets paid must be confirmed through a known phone number, never by replying.
5. **Give a verdict with confidence:** malicious, suspicious, spam or marketing, or legitimate. Show the two or three facts that drive it.
6. **Plan the response for malicious or suspicious mail:** search and quarantine copies across mailboxes (Microsoft Defender Threat Explorer or content search; Google Workspace security investigation tool), block the sender or domain, block the URL at the proxy or DNS filter, and for anyone who clicked and entered credentials, reset the password, revoke sessions and check MFA methods and inbox rules. If credentials were entered or money moved, switch to incident-first-hour.
7. **Draft the reply to the reporter.** Thank them, say what it was in plain words, and what to do if they clicked. Keep it short and blame-free.

## Output

1. Verdict and confidence, with the deciding evidence.
2. A header and link summary table.
3. Response steps for IT, in order, with who approves each.
4. The reply to the reporter, as a draft.

## Boundaries

- Read-only analysis. Quarantine, blocks, resets and messages are for the user to approve and carry out.
- Do not contact the sender, "test" the link, or reply to the attacker.
- Do not accuse a colleague; a compromised supplier mailbox can send a genuine-looking DMARC-pass email.

## Example request

“Our accounts team got an email from a known supplier saying their bank details changed for the next invoice. Headers attached. Is it real, and what should we do?”
