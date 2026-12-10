# NDT Inspection Services Skills

Workflows for non-destructive testing (NDT) service companies that bill customers from field timesheets against a purchase order (PO) or sales order. Each skill keeps rates, quantities, and approvals traceable to the customer's documents and holds anything it cannot support.

## Available

- [NDT timesheet invoice drafter](ndt-timesheet-invoice-drafter/SKILL.md) — check timesheets against the PO and draft an invoice for manpower, equipment, RT film sheets, and consumables at the PO's chargeable rates. Includes a tested pricing script.
- [PO rate card extractor](po-rate-card-extractor/SKILL.md) — pull rates, units, validity, and billing rules out of a PO or sales order into a checkable table.
- [RT film and consumables reconciler](rt-film-consumables-reconciler/SKILL.md) — reconcile film sheets and consumables to shot logs and reports, and decide what is chargeable.
- [PO balance and variation checker](po-balance-variation-checker/SKILL.md) — check a draft against the PO balance and validity, and draft a variation request when work exceeds the order.

## Suggested order

Extract the rates, price the timesheets, reconcile film and consumables, check the PO balance, then review the draft invoice. Each skill also works on its own.

## Use only what you need

1. Open the individual skill folder above and review its `SKILL.md`.
2. Provide only the PO, rate card, and timesheets for the period; remove unrelated customer data first.
3. Follow your AI assistant's current instructions for adding or supplying a skill.
4. Review every draft line and held item against the PO before issuing any invoice. These skills never issue, send, or post anything.

The examples are fictional. Billing rules differ by customer and PO, so each skill tells the assistant to take rules from the document and ask when they are not stated.
