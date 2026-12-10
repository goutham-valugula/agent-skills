---
name: rt-film-consumables-reconciler
description: Reconcile radiographic (RT) film sheet usage and consumables against shot logs, radiographic reports, and stock records, and decide what is chargeable under the PO. Use before billing RT film or consumables, or when film counts and billed quantities disagree.
---

# RT film and consumables reconciler

Check that every film sheet and consumable on a draft invoice is supported by work records, and that it is billable under the customer's PO. Quantities are checked against evidence; rates and billing rules come only from the PO.

## Inputs

- RT film records: film size and type, sheets issued, used, rejected, returned or damaged, by date, job, and weld or joint where recorded.
- Shot logs or radiographic reports: shots or exposures per weld, retakes and the reason for each.
- Consumables usage: penetrant, developer, magnetic ink, chemicals, tapes, markers, and similar, with quantities and dates.
- Stock records or issue slips, if available, and the PO rate card and billing rules.

## Workflow

1. **Establish the PO basis.** Is film billed per sheet, per shot, per weld, or included in a day rate? Are consumables chargeable at all, at a listed rate, or cost plus? Who bears retakes? If the PO is silent, say so and hold the item; do not assume.
2. **Reconcile film quantities.** For each size and period: opening stock + issued − used − rejected − returned = closing stock. Show the arithmetic and any difference. Compare sheets billed with shots recorded, allowing for the film-per-shot ratio the report shows (for example several sheets per exposure for panoramic or multi-film techniques).
3. **Separate chargeable from non-chargeable.** Classify each sheet as production, retake (by cause: technique, processing, equipment, customer-caused), test or calibration, or wastage. Only categories the PO makes chargeable go to the draft; list the rest with their reason.
4. **Check consumables against work.** Compare quantities with the work performed (welds, area, number of tests) using usage the records support. Flag quantities that are implausible for the work, not guessed norms.
5. **Check dates and units.** Film or consumables dated outside the PO validity, units that differ from the rate card (box versus sheet, can versus litre), and items issued but never recorded as used.
6. **List exceptions** with the evidence and the smallest check that resolves each: a missing shot log, an unsigned record, a stock count, a retake reason.
7. **Verify coverage.** Every film sheet and consumable line on the draft appears once, either chargeable with evidence or held with a reason.

## Output

- Film stock reconciliation table with the arithmetic and any difference.
- Chargeable quantities by item and PO line, ready for pricing.
- Not chargeable or held items, with reason and what would resolve them.
- Consumables check: quantity, work it relates to, and the supporting record.
- Questions for the user, ranked by invoice impact.

## Boundaries

Do not invent usage, stock figures, or retake reasons. Do not decide that a retake is customer-caused without evidence. Do not change stock or inspection records, and do not contact the customer or technicians. Radiographic acceptance and safety decisions belong to the responsible qualified person; this skill only reconciles quantities and billing support.

## Example request

“Reconcile March’s RT film sheets and penetrant usage against the shot logs and radiographic reports. Tell me which sheets are chargeable under the PO, which are retakes and why, and anything that doesn’t add up.”
