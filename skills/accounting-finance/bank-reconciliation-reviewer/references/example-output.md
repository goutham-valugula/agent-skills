# Example output: bank reconciliation review

Illustrative only. Every name and figure is fictional. Match the structure, not the content.

**Reviewed:** Example Trading Pte Ltd, operating account, 1–31 Oct 2026, SGD, dates day/month/year.
**Overall status:** Review incomplete. 2 exceptions need a person; 1 balance difference is unexplained.

## 1. Totals check

| Item | Amount (SGD) |
|---|---|
| Opening balance (statement) | 12,400.00 |
| Bank transactions, net (41 rows) | +3,150.00 |
| Expected closing | 15,550.00 |
| Stated closing | 15,538.00 |
| **Difference** | **−12.00** |

The −12.00 difference equals the unmatched bank fee below. It is a candidate explanation, not a conclusion.

## 2. Match table (extract)

| Bank row | Ledger row | Dates | Amount | Status | Evidence | Reviewer question |
|---|---|---|---|---|---|---|
| B7 | L7 | 03 Oct / 02 Oct | 500.00 | Unique likely match | Reference INV1042 in both | Confirm against the invoice |
| B12 | L12; L13 | 09 Oct / 08, 10 Oct | 100.00 | Possible match — review | Two ledger rows share this amount | Which sale does this payment settle? |
| B19 | — | 14 Oct | 250.00 | Possible match — review | L21 agrees on amount and date only | Confirm the payee |

## 3. Exceptions

- **Unmatched bank item:** B33, 29 Oct, −12.00, "Account fee". No ledger row. Next step: check whether the fee was booked.
- **Timing item to check:** B38, 30 Oct, 900.00; L40 has the same amount dated 6 Nov, outside the 5-day window. Next step: confirm the clearing date on the source document.
- **Data issue:** ledger line 44 has an unreadable date. Excluded from matching until corrected in the export.

Coverage: all 41 bank rows and 43 ledger rows appear once in the worksheet. This is a review result, not an official reconciliation.
