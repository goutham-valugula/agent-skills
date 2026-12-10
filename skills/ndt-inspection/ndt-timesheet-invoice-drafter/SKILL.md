---
name: ndt-timesheet-invoice-drafter
description: Draft an invoice from NDT inspection timesheets by checking each line against the customer's PO or sales order and pricing manpower, equipment, RT film sheets, and consumables at the PO's chargeable rates. Use when preparing or checking a draft invoice from field timesheets. To extract the rates from a PO first, use po-rate-card-extractor.
---

# NDT timesheet invoice drafter

Turn approved field timesheets into a reviewable DRAFT invoice for an NDT inspection job. Every amount must trace to a timesheet line and a rate in the customer's PO or sales order. The result is a draft for a person to review, not an issued invoice, a tax calculation, or an accounting entry.

## Inputs and privacy

Ask only for what is needed:

- The timesheets for the billing period: manpower (name, grade, date, normal/overtime/standby hours), equipment (item, days or hours), RT film sheets (film size and count), and consumables used. CSV or spreadsheet exports are best.
- The PO or sales order, any variation or amendment, and its rate card. If the rates are still inside a document, use `po-rate-card-extractor` first.
- Amount already invoiced against this PO, and any earlier invoices for the same period, to avoid double billing.

Use only the files supplied. Do not request logins or system access, and do not upload customer documents anywhere else.

## Workflow

1. **Fix the commercial basis.** Identify the PO or SO number and revision, customer, currency, validity dates, value or quantity ceilings, payment terms, and whether prices include tax. If timesheets span several POs, map each line by its PO or job reference; never guess which PO a line belongs to.
2. **Build the rate table from the PO only.** Rates come from the PO, SO, or an attached rate card, never from memory, a previous customer, or a market rate. Premiums (overtime, night, holiday, standby, minimum hours, day rate versus hourly) must be separate stated rate items. If the PO states a rule but not the rate, mark it `rate not stated` rather than calculating one.
3. **Validate the timesheets before pricing.** Check customer sign-off, dates inside the PO validity, resources and equipment allowed by the PO, duplicate entries, one person logging more than 24 hours a day, and hours that look implausible. Hold failures; do not repair them.
4. **Classify each line:** manpower, equipment, RT film sheets, consumables, or other (mobilisation, travel, standby). Keep the PO's own line item numbers beside each.
5. **Price with the script when possible.** If the assistant can run Python, use `scripts/price_timesheet.py` for the arithmetic, then review its worksheet. Otherwise price by hand: quantity × PO rate, rounded per line, with the arithmetic shown. Unrated, unit-mismatched, expired-rate, ambiguous-rate, unapproved, and duplicate lines are HELD with a reason, never given an estimated amount.
6. **Reconcile RT film sheets and consumables.** Check film counts against shot logs or radiographic reports, and consumables against stated usage, using `rt-film-consumables-reconciler`. Bill them only on the basis the PO states (per film, per shot, per weld, per day, or cost plus), and only if the PO makes them chargeable.
7. **Check the PO balance.** Compare the draft total with the PO value, line quantities, and amount already billed, using `po-balance-variation-checker`. Do not trim or reallocate lines to fit; flag the excess.
8. **Assemble the draft.** Group by PO line item: description, quantity, unit, rate, amount, with a supporting schedule listing the timesheet references behind each line. Show held lines separately with the reason and the question that would release them.
9. **Recheck.** Every priced line traces to one timesheet line and one rate; held and data-issue lines are not in the totals; the subtotal equals the sum of the lines; currency and tax treatment match the PO.

## Optional script

```sh
python scripts/price_timesheet.py --timesheet ts.csv --rates rates.csv --out priced.csv \
  --date-format %d/%m/%Y --po-value 50000 --billed-to-date 12000
```

Timesheet columns: `date, item, quantity, unit` (required) plus `line_id, category, resource, ref, approved`. Rate card columns: `item, unit, rate` (required) plus `currency, valid_from, valid_to, po_line, min_qty`. The script never edits the source files, never guesses dates, applies no multipliers, and never estimates a held line. See `--help`.

## Output

Lead with the PO reviewed, the billing period, and the overall status. Then:

1. The draft invoice lines grouped by PO line, with subtotal and currency. Mark it `DRAFT — not issued`.
2. The supporting schedule: timesheet reference per line.
3. The held-lines list: line, reason, and what would release it.
4. The PO balance check.
5. Assumptions and anything not verified, such as sign-off not checked or tax treatment not stated.

## Boundaries

- Do not issue, send, post, or approve an invoice, and do not change any accounting, ERP, or timesheet record.
- Do not invent a rate, quantity, rule, tax treatment, or customer approval. Do not use a rate from another PO or customer.
- Do not contact the customer or field staff. Draft questions for the user to send instead.
- Do not present a PO-capped or negotiated amount as an invoice total unless the user decides it; flag the difference.
- Treat customer names, rates, and PO values as confidential; keep them out of any public output.

## Example request

“Here are March’s timesheets and the customer’s PO. Check every line against the PO rates, draft the invoice for manpower, equipment, RT film sheets, and consumables, hold anything that can’t be priced or isn’t signed off, and tell me how much of the PO is left. Don’t issue anything.”

## Output shape

A short illustrative sample is in [references/example-output.md](references/example-output.md). Match its structure, not its content; every name and figure in it is fictional.
