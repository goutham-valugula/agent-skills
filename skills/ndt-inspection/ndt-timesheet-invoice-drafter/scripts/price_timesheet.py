#!/usr/bin/env python3
"""Price timesheet lines against a PO rate card and total a DRAFT invoice.

Standard library only. Reads two CSV files, never modifies them, and writes a
priced worksheet CSV plus a JSON summary on stdout. Nothing here is an invoice:
a person must review the worksheet before anything is issued.

Timesheet CSV columns
  required: date, item, quantity, unit
  optional: line_id, category, resource, ref, approved
Rate card CSV columns
  required: item, unit, rate
  optional: currency, valid_from, valid_to, po_line, min_qty

Rules
  - A line is priced only when exactly one rate applies: same item, same unit,
    date inside the rate's validity. Rates are never guessed, converted or
    carried over from another item.
  - Overtime, night, holiday and similar premiums must already be separate
    rate-card items. This script does not apply multipliers.
  - Lines that cannot be priced are HELD with a reason and are left out of the
    totals. Held lines are never given an estimated amount.
  - Possible duplicates are held (same date, item, resource, ref and quantity).
  - If the timesheet has an `approved` column, only yes/y/true/signed lines are priced.
  - Amounts are rounded to 2 decimals per line, half up. Tax is not calculated.
  - Free-text cells that start with = + - @ tab or CR get a leading apostrophe so
    spreadsheets cannot run them as formulas. Numbers are written unchanged.

Example
  python price_timesheet.py --timesheet ts.csv --rates rates.csv --out priced.csv \\
      --date-format %d/%m/%Y --po-value 50000 --billed-to-date 12000
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

PRICED = "Priced"
NO_RATE = "Held: no rate"
UNIT = "Held: unit mismatch"
VALIDITY = "Held: outside rate validity"
AMBIGUOUS = "Held: ambiguous rate"
NOT_APPROVED = "Held: not approved"
DUPLICATE = "Held: possible duplicate"
ISSUE = "Data issue"

TEXT_FIELDS = ("line_id", "category", "item", "unit", "resource", "ref", "currency", "po_line", "note", "reviewer_question")
APPROVED_VALUES = {"yes", "y", "true", "signed", "approved"}
CENT = Decimal("0.01")


def parse_number(raw):
    """Return (Decimal | None, error | None). Empty text is (None, None)."""
    s = (raw or "").strip()
    if not s:
        return None, None
    if re.search(r"\d,\d{1,2}$", s):
        return None, f"ambiguous decimal comma in '{raw}'"
    cleaned = s.replace(",", "")
    try:
        return Decimal(cleaned), None
    except InvalidOperation:
        return None, f"unreadable number '{raw}'"


def parse_date(raw, fmt):
    s = (raw or "").strip()
    if not s:
        return None, None
    try:
        return datetime.strptime(s, fmt).date(), None
    except ValueError:
        return None, f"unreadable date '{raw}' for format {fmt}"


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def safe_cell(value):
    """Prefix text that a spreadsheet could read as a formula (CSV injection)."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def read_csv(path, required):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        names = [n.strip() for n in (reader.fieldnames or [])]
        missing = [c for c in required if c not in names]
        if missing:
            sys.exit(f"{path}: required columns not found: {missing}; available: {names}")
        rows = []
        for line, raw in enumerate(reader, start=2):
            row = {k.strip(): (v or "").strip() for k, v in raw.items() if k}
            if any(row.values()):
                rows.append((line, row))
        return names, rows


def load_rates(path, date_format):
    _, raw_rows = read_csv(path, ("item", "unit", "rate"))
    rates, problems = [], []
    for line, r in raw_rows:
        rate, e1 = parse_number(r.get("rate"))
        start, e2 = parse_date(r.get("valid_from"), date_format)
        end, e3 = parse_date(r.get("valid_to"), date_format)
        min_qty, e4 = parse_number(r.get("min_qty"))
        errs = [e for e in (e1, e2, e3, e4) if e]
        if rate is None and not e1:
            errs.append("missing rate")
        if errs:
            problems.append(f"rate card line {line}: {'; '.join(errs)}")
            continue
        rates.append({"line": line, "item": norm(r["item"]), "unit": norm(r["unit"]), "rate": rate,
                      "from": start, "to": end, "po_line": r.get("po_line", ""),
                      "currency": r.get("currency", ""), "min_qty": min_qty})
    return rates, problems


def find_rate(row, rates):
    """Return (rate row | None, status | None, note)."""
    same_item = [r for r in rates if r["item"] == norm(row["item"])]
    same_unit = [r for r in same_item if r["unit"] == norm(row["unit"])]
    if not same_item:
        return None, NO_RATE, "no rate-card entry for this item"
    if not same_unit:
        units = ", ".join(sorted({r["unit"] for r in same_item}))
        return None, UNIT, f"rate card prices this item per: {units}"
    live = [r for r in same_unit if (r["from"] is None or r["from"] <= row["date"]) and (r["to"] is None or row["date"] <= r["to"])]
    if not live:
        return None, VALIDITY, "no rate is valid on this date"
    if len({(r["rate"], r["currency"]) for r in live}) > 1:
        return None, AMBIGUOUS, f"{len(live)} different rates apply (rate card lines {', '.join(str(r['line']) for r in live)})"
    return live[0], None, ""


def price(timesheet_rows, rates, has_approval, date_format):
    lines = []
    for line, r in timesheet_rows:
        qty, e1 = parse_number(r.get("quantity"))
        when, e2 = parse_date(r.get("date"), date_format)
        errs = [e for e in (e1, e2) if e]
        if qty is None and not e1:
            errs.append("missing quantity")
        if when is None and not e2:
            errs.append("missing date")
        if qty is not None and qty <= 0:
            errs.append("quantity must be greater than zero (corrections need a credit note, not a negative line)")
        lines.append({"line": line, "raw": r, "qty": qty, "date": when, "errs": errs,
                      "key": None})
    counts = Counter()
    for l in lines:
        if not l["errs"]:
            r = l["raw"]
            l["key"] = (l["date"], norm(r.get("item")), norm(r.get("resource")), norm(r.get("ref")), l["qty"])
            counts[l["key"]] += 1

    out = []
    for l in lines:
        r = l["raw"]
        rec = {"line_id": r.get("line_id") or f"T{l['line']}", "source_line": l["line"],
               "date": l["date"].isoformat() if l["date"] else "", "category": r.get("category", ""),
               "item": r.get("item", ""), "resource": r.get("resource", ""), "ref": r.get("ref", ""),
               "quantity": "" if l["qty"] is None else str(l["qty"]), "unit": r.get("unit", ""),
               "billed_quantity": "", "rate": "", "currency": "", "amount": "", "po_line": "",
               "status": "", "note": "", "reviewer_question": ""}
        amount = None
        if l["errs"]:
            rec["status"], rec["note"] = ISSUE, "; ".join(l["errs"])
            rec["reviewer_question"] = "Correct this line in the source timesheet. It was excluded from pricing."
        elif counts[l["key"]] > 1:
            rec["status"] = DUPLICATE
            rec["note"] = f"{counts[l['key']]} lines share the same date, item, resource, reference and quantity"
            rec["reviewer_question"] = "Is this a genuine repeat or a double entry? Keep one line only if it is a double entry."
        elif has_approval and norm(r.get("approved")) not in APPROVED_VALUES:
            rec["status"] = NOT_APPROVED
            rec["note"] = f"approved = '{r.get('approved', '')}'"
            rec["reviewer_question"] = "Obtain the customer's sign-off for this line before billing."
        else:
            rate, status, note = find_rate(dict(r, date=l["date"]), rates)
            if status:
                rec["status"], rec["note"] = status, note
                rec["reviewer_question"] = "Confirm the contractual rate with the PO, then add it to the rate card or remove the line."
            else:
                billed = l["qty"]
                if rate["min_qty"] is not None and billed < rate["min_qty"]:
                    billed = rate["min_qty"]
                    rec["note"] = f"minimum billable quantity {rate['min_qty']} applied"
                amount = (billed * rate["rate"]).quantize(CENT, rounding=ROUND_HALF_UP)
                rec.update(status=PRICED, billed_quantity=str(billed), rate=str(rate["rate"]),
                           currency=rate["currency"], amount=str(amount), po_line=rate["po_line"])
        rec["_amount"] = amount
        out.append(rec)
    return out


def run(args):
    out_path = Path(args.out).resolve()
    for source in (args.timesheet, args.rates):
        if out_path == Path(source).resolve():
            sys.exit("refusing to write the worksheet over a source file")
    if out_path.exists() and not args.force:
        sys.exit(f"{args.out} already exists; choose another name or pass --force")

    rates, rate_problems = load_rates(args.rates, args.date_format)
    names, rows = read_csv(args.timesheet, ("date", "item", "quantity", "unit"))
    sheet = price(rows, rates, "approved" in names, args.date_format)

    fields = [k for k in sheet[0].keys() if not k.startswith("_")] if sheet else ["status"]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for rec in sheet:
            writer.writerow({k: (safe_cell(rec[k]) if k in TEXT_FIELDS else rec[k]) for k in fields})

    priced = [r for r in sheet if r["status"] == PRICED]
    held = [r for r in sheet if r["status"] not in (PRICED, ISSUE)]
    by_currency = defaultdict(lambda: Decimal(0))
    by_category = defaultdict(lambda: defaultdict(lambda: Decimal(0)))
    by_po_line = defaultdict(lambda: defaultdict(lambda: Decimal(0)))
    for r in priced:
        cur = r["currency"] or "unspecified"
        by_currency[cur] += r["_amount"]
        by_category[r["category"] or "uncategorised"][cur] += r["_amount"]
        by_po_line[r["po_line"] or "no PO line"][cur] += r["_amount"]

    summary = {
        "timesheet_lines": len(sheet),
        "status_counts": dict(Counter(r["status"] for r in sheet)),
        "draft_subtotal_by_currency": {k: str(v) for k, v in by_currency.items()},
        "by_category": {k: {c: str(v) for c, v in d.items()} for k, d in by_category.items()},
        "by_po_line": {k: {c: str(v) for c, v in d.items()} for k, d in by_po_line.items()},
        "held_lines": len(held),
        "data_issue_lines": sum(1 for r in sheet if r["status"] == ISSUE),
        "rate_card_problems": rate_problems,
        "approval_checked": "approved" in names,
        "coverage_ok": len({r["source_line"] for r in sheet}) == len(rows) == len(sheet),
        "worksheet": str(out_path),
        "notes": ["DRAFT only. Held lines are excluded from totals. Tax is not calculated."],
    }
    if len(by_currency) > 1:
        summary["warning"] = "more than one currency in the draft; do not add the subtotals together"
    if not summary["approval_checked"]:
        summary["notes"].append("No 'approved' column: customer sign-off was not checked.")
    if args.po_value is not None:
        billed = args.billed_to_date or Decimal(0)
        before = args.po_value - billed
        subtotal = sum(by_currency.values(), Decimal(0))
        excess = max(subtotal - before, Decimal(0))
        summary["po_check"] = {
            "po_value": str(args.po_value), "billed_to_date": str(billed),
            "remaining_before_draft": str(before), "draft_subtotal": str(subtotal),
            "remaining_after_draft": str(before - subtotal), "draft_exceeds_po_by": str(excess),
            "note": "Compare like with like (tax-inclusive or exclusive, same currency). "
                    + ("The excess should be held or covered by a variation or PO amendment." if excess else ""),
        }
    return summary


def build_parser():
    p = argparse.ArgumentParser(description="Price timesheet lines against a PO rate card (draft only).")
    p.add_argument("--timesheet", required=True, help="timesheet CSV (read only)")
    p.add_argument("--rates", required=True, help="rate card CSV extracted from the PO or SO (read only)")
    p.add_argument("--out", required=True, help="priced worksheet CSV to create")
    p.add_argument("--force", action="store_true", help="allow overwriting an existing worksheet")
    p.add_argument("--date-format", default="%Y-%m-%d", help="strptime format for all dates, e.g. %%d/%%m/%%Y (never guessed)")
    p.add_argument("--po-value", type=Decimal, help="PO or SO value, enables the PO balance check")
    p.add_argument("--billed-to-date", type=Decimal, help="amount already invoiced against this PO")
    return p


def main(argv=None):
    summary = run(build_parser().parse_args(argv))
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    main()
