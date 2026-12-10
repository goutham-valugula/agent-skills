# Example output: draft invoice from timesheets

Illustrative only. Every name, number and figure is fictional. Match the structure, not the content.

**Reviewed:** PO EX-2026-0412 rev B, Example Pipeline Co, USD, prices exclude tax. Timesheets 1–31 March 2026 (46 lines).
**Status:** DRAFT — not issued. 41 lines priced, 5 held.

## Draft invoice lines

| PO line | Description | Qty | Unit | Rate | Amount |
|---|---|---|---|---|---|
| 10 | NDT technician Level II, normal | 192 | hour | 30.00 | 5,760.00 |
| 11 | NDT technician Level II, overtime | 14 | hour | 45.00 | 630.00 |
| 20 | RT film 10x48, supplied and processed | 420 | sheet | 4.50 | 1,890.00 |
| 30 | RT camera and source, daily | 12 | day | 120.00 | 1,440.00 |
| 40 | Penetrant consumables | 30 | each | 8.00 | 240.00 |
| | **Draft subtotal (excluding tax)** | | | | **9,960.00** |

Tax is not calculated; the PO states prices exclude tax, but the tax rate and treatment were not supplied.

## Supporting schedule (extract)

| PO line | Timesheets |
|---|---|
| 10 | TS-0301 to TS-0331 (24 lines; person, date, hours on each) |
| 20 | Film sheets FS-01 to FS-12, reconciled to shot log SL-03 (see below) |

## Held lines (not in the totals)

| Line | Reason | What would release it |
|---|---|---|
| TS-0317 | Not approved: no customer sign-off | Signed timesheet from the customer representative |
| TS-0322 | No rate: "Standby, heavy equipment" is not in the rate card | Confirm the contractual standby rate in the PO |
| TS-0325, TS-0326 | Possible duplicate: same date, person, reference and hours | Confirm whether this is a double entry |
| TS-0330 | Outside rate validity: consumable rate expired 28 Feb | Confirm the rate in force or a PO amendment |

## PO balance check

PO value 50,000.00; invoiced to date 12,000.00; this draft 9,960.00; remaining after this draft 28,040.00. Held lines would add an unknown amount until rated. No line quantity ceiling was stated in the PO.

## Assumptions and not verified

Customer sign-off was checked from the `approved` column only. Film counts agree with the shot log except 6 sheets for retakes, which the PO does not say are chargeable; they were left off the draft pending confirmation.
