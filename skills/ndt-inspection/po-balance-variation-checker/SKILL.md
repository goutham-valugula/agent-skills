---
name: po-balance-variation-checker
description: Check a draft invoice against the PO or sales order value, line quantities, validity, and earlier invoices, and prepare a variation or PO amendment request when work exceeds what was ordered. Use before issuing an NDT service invoice or when a PO may be running out.
---

# PO balance and variation checker

Make sure a draft invoice stays inside what the customer actually ordered, and that work beyond it is handled through a variation or PO amendment before billing. This skill reports and drafts; it never trims, reallocates, or sends anything.

## Workflow

1. **Establish the commitment.** PO or SO number and revision, original value, approved variations, currency, validity dates, tax basis, and any line-level quantity or value ceilings. Add only variations that are approved and documented.
2. **Establish what is already billed.** Earlier invoices and credit notes against this PO, by PO line. If the billed-to-date figure is not supplied, ask for it; do not assume zero.
3. **Add the draft.** Take the draft invoice lines by PO line, in the same currency and tax basis. If bases differ, show the difference instead of comparing.
4. **Compute balances.** For the whole PO and for each line: ordered, billed to date, this draft, remaining after the draft, and percentage consumed. Show the arithmetic.
5. **Detect problems.** Total or line overrun, a draft that uses most of the remaining balance, work dated after the PO expiry or before its start, lines with no PO line, work for items the PO does not list, and approaching ceilings with likely future work if the user supplied a schedule.
6. **Decide what is billable now.** Separate lines within the PO from the excess. Do not trim or move lines between PO lines to fit; present options: bill within the PO and hold the rest, request a variation, or request a PO amendment, with the consequences of each.
7. **Draft the request.** If a variation or amendment is needed, draft a concise request for the user to send: work performed, dates, quantities, rates applied, amount, the PO lines affected, and supporting timesheet references. Label it `Draft — not sent`.
8. **Verify.** Totals equal the sum of the lines, the remaining balance is consistent with the ordered and billed figures, and no overrun is hidden by netting lines.

## Output

- Balance table: ordered, billed, this draft, remaining, percent used, for the PO and each line.
- Findings ranked by invoice impact: overruns, expiry, unlisted items.
- Options for the excess with consequences, and a recommended next step.
- Draft variation or amendment request, if needed, marked not sent.
- Assumptions and unknowns, such as missing billed-to-date or an unclear tax basis.

## Boundaries

Do not issue, approve, or amend any PO, invoice, or accounting record, and do not contact the customer. Do not treat verbal approval as a variation unless the user supplies the written record. Do not net an overrun on one line against spare value on another unless the PO allows it. For contract or dispute questions, state the facts and refer the user to their commercial or legal contact.

## Example request

“This draft invoice is 9,960 against a 50,000 PO with 12,000 already billed. Check each PO line and the validity dates, tell me what’s left, and if anything exceeds the PO draft a variation request I can review. Don’t send anything.”
