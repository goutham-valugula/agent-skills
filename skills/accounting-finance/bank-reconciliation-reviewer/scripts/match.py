#!/usr/bin/env python3
"""Deterministic first pass for the bank-reconciliation-reviewer skill.

Standard library only. Reads a bank CSV and a ledger CSV, never modifies them,
and writes a review worksheet CSV plus a JSON summary on stdout.

A match here is a suggestion for a person to check. It is not a reconciliation,
an accounting entry, or proof of payment.

Rules (the same ones the skill describes):
  - Rows are only compared when the amount is exactly equal and the dates are
    within --window days.
  - "Unique likely match" needs a one-to-one pair AND evidence beyond amount and
    date (a shared reference or overlapping description). Amount and date alone
    is only ever "Possible match - review".
  - Rows with several candidates are never paired; every candidate is listed.
  - Unreadable dates or amounts are reported as "Data issue", never repaired.
  - Every source row appears exactly once in the worksheet.
  - Free-text cells that start with = + - @ tab or CR get a leading apostrophe so
    spreadsheets cannot run them as formulas. Amounts are left as written.

Example:
  python match.py --bank bank.csv --ledger ledger.csv --out worksheet.csv \\
      --date-format %d/%m/%Y --window 5
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

UNIQUE = "Unique likely match"
POSSIBLE = "Possible match — review"
UNMATCHED_BANK = "Unmatched bank item"
UNMATCHED_LEDGER = "Unmatched ledger item"
DUPLICATE = "Possible duplicate"
TIMING = "Timing item to check"
ISSUE = "Data issue"

# Free-text worksheet columns come from untrusted exports. They are escaped so a
# spreadsheet never runs them as formulas. Amount and date columns are not touched.
TEXT_FIELDS = ("row_id", "description", "reference", "candidate_ids", "evidence", "reviewer_question")

COLUMN_DEFAULTS = {"date": "Date", "amount": "Amount", "desc": "Description", "ref": "Reference"}


def safe_cell(value):
    """Prefix text that a spreadsheet could read as a formula (CSV injection)."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def parse_amount(raw):
    """Return (Decimal | None, error | None). Empty text is (None, None)."""
    s = (raw or "").strip()
    if not s:
        return None, None
    if re.search(r"\d,\d{1,2}$", s):
        return None, f"ambiguous decimal comma in '{raw}'"
    negative = "-" in s or ("(" in s and ")" in s)
    cleaned = re.sub(r"[^\d.]", "", s)
    if not re.search(r"\d", cleaned) or cleaned.count(".") > 1:
        return None, f"unreadable amount '{raw}'"
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        return None, f"unreadable amount '{raw}'"
    return (-value if negative else value), None


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def tokens(*texts):
    return {t for text in texts for t in norm(text).split() if len(t) >= 3}


def evidence(bank_row, ledger_row):
    """Strongest non-amount evidence linking two rows: 'reference', 'description' or 'none'."""
    b_ref, l_ref = norm(bank_row["ref"]), norm(ledger_row["ref"])
    b_all = norm(bank_row["ref"] + " " + bank_row["desc"])
    l_all = norm(ledger_row["ref"] + " " + ledger_row["desc"])
    if b_ref and len(b_ref) >= 3 and (b_ref == l_ref or b_ref in l_all):
        return "reference"
    if l_ref and len(l_ref) >= 3 and l_ref in b_all:
        return "reference"
    bt, lt = tokens(bank_row["ref"], bank_row["desc"]), tokens(ledger_row["ref"], ledger_row["desc"])
    if bt and lt and len(bt & lt) / len(bt | lt) >= 0.5:
        return "description"
    return "none"


def pick(requested, default, fieldnames, required):
    """Choose a column name. Optional columns missing from the file become None."""
    name = requested or default
    if name in fieldnames:
        return name
    if requested or required:
        sys.exit(f"column '{name}' not found; available columns: {fieldnames}")
    return None


def load(path, side, args, date_format):
    prefix = "bank" if side == "B" else "ledger"
    given = {k: getattr(args, f"{prefix}_{k}") for k in ("id", "date", "amount", "debit", "credit", "desc", "ref")}
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        names = reader.fieldnames or []
        cols = {
            "id": pick(given["id"], None, names, False) if given["id"] else None,
            "date": pick(given["date"], COLUMN_DEFAULTS["date"], names, True),
            "desc": pick(given["desc"], COLUMN_DEFAULTS["desc"], names, False),
            "ref": pick(given["ref"], COLUMN_DEFAULTS["ref"], names, False),
        }
        split = bool(given["debit"] or given["credit"])
        if split:
            cols["debit"] = pick(given["debit"], None, names, False) if given["debit"] else None
            cols["credit"] = pick(given["credit"], None, names, False) if given["credit"] else None
        else:
            cols["amount"] = pick(given["amount"], COLUMN_DEFAULTS["amount"], names, True)
        invert = side == "L" and args.ledger_invert
        for line, raw in enumerate(reader, start=2):
            if not any((v or "").strip() for v in raw.values()):
                continue
            issues = []
            try:
                when = datetime.strptime((raw[cols["date"]] or "").strip(), date_format).date()
            except ValueError:
                when = None
                issues.append(f"unreadable date '{raw[cols['date']]}' for format {date_format}")
            if split:
                cr, cr_err = parse_amount(raw[cols["credit"]]) if cols["credit"] else (None, None)
                db, db_err = parse_amount(raw[cols["debit"]]) if cols["debit"] else (None, None)
                issues += [e for e in (cr_err, db_err) if e]
                amount = None if (cr is None and db is None) else (cr or Decimal(0)) - (db or Decimal(0))
                if amount is None and not (cr_err or db_err):
                    issues.append("missing amount")
            else:
                amount, err = parse_amount(raw[cols["amount"]])
                if err:
                    issues.append(err)
                elif amount is None:
                    issues.append("missing amount")
            if amount is not None and invert:
                amount = -amount
            rows.append({
                "side": side,
                "key": f"{side}:{line}",
                "line": line,
                "id": (raw[cols["id"]] or "").strip() if cols["id"] else f"{side}{line}",
                "date": when,
                "amount": None if issues and amount is None else amount,
                "desc": (raw[cols["desc"]] or "").strip() if cols["desc"] else "",
                "ref": (raw[cols["ref"]] or "").strip() if cols["ref"] else "",
                "issues": issues,
            })
    ids = Counter(r["id"] for r in rows)
    for r in rows:
        if ids[r["id"]] > 1:
            r["issues"].append(f"duplicate id '{r['id']}'")
    return rows


def duplicate_groups(rows):
    groups = defaultdict(list)
    for r in rows:
        if not r["issues"]:
            groups[(r["date"], r["amount"], norm(r["desc"]), norm(r["ref"]))].append(r)
    return {r["key"]: [x["id"] for x in g] for g in groups.values() if len(g) > 1 for r in g}


def review(bank, ledger, window):
    by_amount = defaultdict(list)
    for l in ledger:
        if not l["issues"]:
            by_amount[l["amount"]].append(l)
    fwd, rev = defaultdict(list), defaultdict(list)
    for b in bank:
        if b["issues"]:
            continue
        for l in by_amount.get(b["amount"], []):
            diff = abs((b["date"] - l["date"]).days)
            if diff <= window:
                ev = evidence(b, l)
                fwd[b["key"]].append((l, diff, ev))
                rev[l["key"]].append((b, diff, ev))

    dup = {"B": duplicate_groups(bank), "L": duplicate_groups(ledger)}
    out = []

    def timing_hint(row, others):
        pool = [o for o in others if not o["issues"] and o["amount"] == row["amount"] and not (fwd if row["side"] == "L" else rev).get(o["key"])]
        if not pool:
            return None
        nearest = min(pool, key=lambda o: abs((o["date"] - row["date"]).days))
        return nearest, abs((nearest["date"] - row["date"]).days)

    for row, own_cands, other_cands, others in (
        [(b, fwd, rev, ledger) for b in bank] + [(l, rev, fwd, bank) for l in ledger]
    ):
        cands = own_cands.get(row["key"], [])
        other = "ledger" if row["side"] == "B" else "bank"
        ids, diffs, ev_text, question = "", "", "", ""
        if row["issues"]:
            status, ev_text = ISSUE, "; ".join(row["issues"])
            question = "Correct or clarify this row in the source export; it was excluded from matching."
        else:
            if cands:
                ids = ";".join(c[0]["id"] for c in cands)
                diffs = ";".join(str(c[1]) for c in cands)
                ev_text = "; ".join(f"{c[0]['id']}: amount equal, {c[1]} day(s) apart, {(c[2] + ' match') if c[2] != 'none' else 'no reference or description link'}" for c in cands)
            unique = False
            if len(cands) == 1:
                partner, _, ev = cands[0]
                unique = ev != "none" and len(other_cands.get(partner["key"], [])) == 1
            if cands:
                if unique:
                    status, question = UNIQUE, f"Confirm against the {other} source document."
                elif len(cands) == 1:
                    status = POSSIBLE
                    question = "Amount and date agree but little else links them. Confirm payee or reference." if cands[0][2] == "none" else f"The {other} row also matches another row here. Which one is correct?"
                else:
                    status = POSSIBLE
                    question = f"{len(cands)} {other} rows share this amount within the window. Which one is correct?"
            else:
                status = UNMATCHED_BANK if row["side"] == "B" else UNMATCHED_LEDGER
                hint = timing_hint(row, others)
                if hint:
                    near, gap = hint
                    status = TIMING
                    ids, diffs = near["id"], str(gap)
                    ev_text = f"{other} row {near['id']} has the same amount but is {gap} day(s) apart (window is {window})"
                    question = "Check whether this is a clearing delay or a different transaction."
                else:
                    ev_text = f"no {other} row with this amount within {window} day(s)"
                    question = f"Find the {other} record for this item, or explain why none exists."
            if row["key"] in dup[row["side"]]:
                ev_text = (f"same date, amount and text as {', '.join(dup[row['side']][row['key']])}. " + ev_text).strip()
                status, question = DUPLICATE, "Confirm whether these are genuine repeat transactions or a double entry."
        out.append({
            "side": "bank" if row["side"] == "B" else "ledger",
            "row_id": row["id"],
            "source_line": row["line"],
            "date": row["date"].isoformat() if row["date"] else "",
            "amount": "" if row["amount"] is None else str(row["amount"]),
            "description": row["desc"],
            "reference": row["ref"],
            "status": status,
            "candidate_ids": ids,
            "date_diff_days": diffs,
            "evidence": ev_text,
            "reviewer_question": question,
        })
    return out


def run(args):
    out_path = Path(args.out).resolve()
    for source in (args.bank, args.ledger):
        if out_path == Path(source).resolve():
            sys.exit("refusing to write the worksheet over a source file")
    if out_path.exists() and not args.force:
        sys.exit(f"{args.out} already exists; choose another name or pass --force")

    ledger_format = args.ledger_date_format or args.date_format
    bank = load(args.bank, "B", args, args.date_format)
    ledger = load(args.ledger, "L", args, ledger_format)
    sheet = review(bank, ledger, args.window)

    fields = list(sheet[0].keys()) if sheet else ["side", "row_id", "status"]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: (safe_cell(v) if k in TEXT_FIELDS else v) for k, v in r.items()} for r in sheet)

    def total(rows):
        return sum((r["amount"] for r in rows if not r["issues"]), Decimal(0))

    bank_total, ledger_total = total(bank), total(ledger)
    summary = {
        "bank_rows": len(bank),
        "ledger_rows": len(ledger),
        "bank_total": str(bank_total),
        "ledger_total": str(ledger_total),
        "bank_minus_ledger": str(bank_total - ledger_total),
        "rows_excluded_from_totals": sum(1 for r in bank + ledger if r["issues"]),
        "status_counts": dict(Counter(r["status"] for r in sheet)),
        "coverage_ok": (
            sum(1 for r in sheet if r["side"] == "bank") == len(bank)
            and sum(1 for r in sheet if r["side"] == "ledger") == len(ledger)
            and len({(r["side"], r["source_line"]) for r in sheet}) == len(sheet)
        ),
        "worksheet": str(out_path),
        "note": "Review worksheet only. This is not a reconciliation or an accounting entry.",
    }
    if args.opening is not None and args.closing is not None:
        expected = args.opening + bank_total
        summary["balance_check"] = {
            "opening": str(args.opening),
            "bank_transactions_total": str(bank_total),
            "expected_closing": str(expected),
            "stated_closing": str(args.closing),
            "difference": str(args.closing - expected),
        }
    return summary


def build_parser():
    p = argparse.ArgumentParser(description="Deterministic first pass for bank-vs-ledger review.")
    p.add_argument("--bank", required=True, help="bank export CSV (read only)")
    p.add_argument("--ledger", required=True, help="ledger or bookkeeping export CSV (read only)")
    p.add_argument("--out", required=True, help="review worksheet CSV to create")
    p.add_argument("--force", action="store_true", help="allow overwriting an existing worksheet")
    p.add_argument("--date-format", default="%Y-%m-%d", help="strptime format, e.g. %%d/%%m/%%Y (never guessed)")
    p.add_argument("--ledger-date-format", help="override the date format for the ledger file")
    p.add_argument("--window", type=int, default=5, help="max days between matched dates (default 5)")
    p.add_argument("--opening", type=Decimal, help="opening balance, enables the balance check")
    p.add_argument("--closing", type=Decimal, help="closing balance, enables the balance check")
    p.add_argument("--ledger-invert", action="store_true", help="negate ledger amounts when its sign convention is opposite to the bank's")
    for side in ("bank", "ledger"):
        for col in ("id", "date", "amount", "debit", "credit", "desc", "ref"):
            note = " (amount = credit - debit, money in positive)" if col in ("debit", "credit") else ""
            p.add_argument(f"--{side}-{col}", help=f"{side} column for {col}{note}")
    return p


def main(argv=None):
    summary = run(build_parser().parse_args(argv))
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    main()
