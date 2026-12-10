---
name: po-rate-card-extractor
description: Extract the chargeable rates and billing rules from a customer PO, sales order, or contract into a structured rate table, with source clauses, validity dates, and ambiguities flagged. Use before pricing NDT timesheets or when checking what a PO actually allows to be billed.
---

# PO rate card extractor

Turn the commercial wording of a PO or sales order into a rate table a person can check and a pricing step can use. Extract what the document says; never fill gaps with usual practice or other customers' rates.

## Workflow

1. **Identify the documents.** PO or SO number and revision, customer, date, currency, validity period, and any attached quotation, rate schedule, contract, or variation. Note which document the PO says takes precedence if they differ.
2. **Find every chargeable item.** Manpower by grade or role, equipment by item, RT film by size, consumables, and other charges (mobilisation, demobilisation, travel, accommodation, standby, waiting time, report issue, minimum charges).
3. **Record each rate as one explicit row:** item, description, unit (hour, day, shift, sheet, shot, weld, each, lump sum), rate, currency, valid from, valid to, PO line number, minimum quantity, and the source (page, clause, or table).
4. **Expand premiums into explicit items.** If the PO says overtime is 1.5× normal, add a separate overtime row and mark the rate `derived`, showing the calculation and the clause. If the multiplier or the base is unclear, do not derive it; mark it `rate not stated`.
5. **Capture the billing rules** that change what can be charged: what counts as a billable hour or day, minimum hours, travel time, standby and idle conditions, whether equipment rates include an operator or consumables, what is included in a manpower rate, who bears retakes, cost-plus or markup terms, rounding, and any rate escalation or review date.
6. **Capture the limits:** PO value, line quantity ceilings, validity end date, approval or sign-off requirements, invoicing instructions, payment terms, and whether prices include tax.
7. **Flag problems:** conflicts between documents, rates that appear twice with different values, units that don't match how work is recorded (for example a day rate for equipment logged in hours), expired or future-dated rates, missing grades, and unreadable pages.
8. **Check the extraction.** Every row has a source; every derived rate shows its working; no rate was invented; counts of items in the document and in the table agree.

## Output

- Document summary: PO number and revision, customer, currency, validity, value, tax basis.
- Rate table in CSV-ready columns: `item, description, unit, rate, currency, valid_from, valid_to, po_line, min_qty, source, note`. These columns match the rate card read by `ndt-timesheet-invoice-drafter`'s `price_timesheet.py`.
- Billing rules and limits, each with its source.
- Flags and questions for the user, ranked by effect on the invoice.

## Boundaries

Do not invent or round a rate, and do not copy a rate from another PO, quote, or customer. Do not interpret ambiguous commercial terms as agreed; list them as questions. Do not contact the customer or amend any record. Treat rates and PO values as confidential.

## Example request

“Extract the rate table and billing rules from this PO and its attached rate schedule. Expand overtime into its own rows only where the multiplier is stated, flag anything that conflicts, and give me CSV-ready columns.”
