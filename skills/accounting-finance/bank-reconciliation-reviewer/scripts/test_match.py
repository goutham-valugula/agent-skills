import csv
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import match

HEADER = "Date,Description,Reference,Amount\n"


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_match(self, bank, ledger, *extra):
        (self.dir / "bank.csv").write_text(HEADER + bank, encoding="utf-8")
        (self.dir / "ledger.csv").write_text(HEADER + ledger, encoding="utf-8")
        out = self.dir / "worksheet.csv"
        argv = ["--bank", str(self.dir / "bank.csv"), "--ledger", str(self.dir / "ledger.csv"), "--out", str(out), *extra]
        with redirect_stdout(io.StringIO()):
            summary = match.main(argv)
        with open(out, newline="", encoding="utf-8-sig") as fh:
            return summary, {(r["side"], r["row_id"]): r for r in csv.DictReader(fh)}

    def test_reference_evidence_gives_unique_match(self):
        s, rows = self.run_match("2026-10-02,ACME LTD INV1042,INV1042,500.00\n", "2026-10-01,Invoice 1042 Acme,INV1042,500.00\n")
        self.assertEqual(rows[("bank", "B2")]["status"], match.UNIQUE)
        self.assertEqual(rows[("ledger", "L2")]["status"], match.UNIQUE)
        self.assertTrue(s["coverage_ok"])

    def test_amount_and_date_only_is_never_unique(self):
        _, rows = self.run_match("2026-10-02,Transfer,,250.00\n", "2026-10-02,Misc receipt,,250.00\n")
        self.assertEqual(rows[("bank", "B2")]["status"], match.POSSIBLE)

    def test_ambiguous_candidates_are_not_paired(self):
        _, rows = self.run_match("2026-10-02,Payment,,100.00\n", "2026-10-01,Sale A,,100.00\n2026-10-03,Sale B,,100.00\n")
        self.assertEqual(rows[("bank", "B2")]["status"], match.POSSIBLE)
        self.assertEqual(rows[("bank", "B2")]["candidate_ids"], "L2;L3")
        self.assertEqual(rows[("ledger", "L2")]["status"], match.POSSIBLE)

    def test_unmatched_and_timing(self):
        _, rows = self.run_match("2026-10-02,Fee,,-12.00\n2026-10-03,Receipt,,900.00\n", "2026-10-25,Receipt late,,900.00\n")
        self.assertEqual(rows[("bank", "B2")]["status"], match.UNMATCHED_BANK)
        self.assertEqual(rows[("bank", "B3")]["status"], match.TIMING)
        self.assertEqual(rows[("ledger", "L2")]["status"], match.TIMING)

    def test_data_issues_are_reported_not_repaired(self):
        s, rows = self.run_match("31/10/2026,Bad date,,10.00\n2026-10-05,No amount,,\n2026-10-06,Comma,,\"1,5\"\n", "2026-10-06,Other,,10.00\n")
        for line in ("B2", "B3", "B4"):
            self.assertEqual(rows[("bank", line)]["status"], match.ISSUE)
        self.assertEqual(s["rows_excluded_from_totals"], 3)
        self.assertTrue(s["coverage_ok"])

    def test_duplicates_are_flagged(self):
        _, rows = self.run_match("2026-10-02,Coffee,,-4.50\n2026-10-02,Coffee,,-4.50\n", "2026-10-02,Coffee,,-4.50\n")
        self.assertEqual(rows[("bank", "B2")]["status"], match.DUPLICATE)
        self.assertEqual(rows[("bank", "B3")]["status"], match.DUPLICATE)

    def test_balance_check_arithmetic_and_no_reconciled_claim(self):
        s, _ = self.run_match("2026-10-02,A,,100.00\n2026-10-03,B,,-40.00\n", "2026-10-02,A,,100.00\n", "--opening", "1000", "--closing", "1050")
        check = s["balance_check"]
        self.assertEqual(check["expected_closing"], "1060.00")
        self.assertEqual(check["difference"], "-10.00")
        self.assertNotIn("reconciled", json.dumps(s).lower().replace("not a reconciliation", ""))

    def test_sources_are_never_modified_or_overwritten(self):
        self.run_match("2026-10-02,A,,100.00\n", "2026-10-02,A,,100.00\n")
        before = hashlib.sha256((self.dir / "bank.csv").read_bytes()).hexdigest()
        with self.assertRaises(SystemExit):
            match.main(["--bank", str(self.dir / "bank.csv"), "--ledger", str(self.dir / "ledger.csv"), "--out", str(self.dir / "bank.csv"), "--force"])
        with self.assertRaises(SystemExit):
            self.run_match("2026-10-02,A,,100.00\n", "2026-10-02,A,,100.00\n")  # worksheet exists, no --force
        self.assertEqual(before, hashlib.sha256((self.dir / "bank.csv").read_bytes()).hexdigest())

    def test_debit_credit_columns_and_invert(self):
        (self.dir / "bank.csv").write_text("Date,Description,Reference,Debit,Credit\n2026-10-02,Pay,REF9,,75.00\n", encoding="utf-8")
        (self.dir / "ledger.csv").write_text("Date,Description,Reference,Debit,Credit\n2026-10-02,Pay,REF9,75.00,\n", encoding="utf-8")
        out = self.dir / "w.csv"
        with redirect_stdout(io.StringIO()):
            match.main(["--bank", str(self.dir / "bank.csv"), "--ledger", str(self.dir / "ledger.csv"), "--out", str(out),
                        "--bank-debit", "Debit", "--bank-credit", "Credit", "--ledger-debit", "Debit", "--ledger-credit", "Credit", "--ledger-invert"])
        with open(out, newline="", encoding="utf-8-sig") as fh:
            statuses = {r["side"]: r["status"] for r in csv.DictReader(fh)}
        self.assertEqual(statuses, {"bank": match.UNIQUE, "ledger": match.UNIQUE})

    def test_formula_like_text_is_neutralised_but_amounts_are_not(self):
        bank = '2026-10-02,"=HYPERLINK(""http://example.test"",""x"")",@cmd,-12.00\n2026-10-03,-refund note,+1,5.00\n'
        _, rows = self.run_match(bank, "2026-10-09,Other,,99.00\n")
        first = rows[("bank", "B2")]
        self.assertEqual(first["description"], "'=HYPERLINK(\"http://example.test\",\"x\")")
        self.assertEqual(first["reference"], "'@cmd")
        self.assertEqual(first["amount"], "-12.00")
        self.assertEqual(rows[("bank", "B3")]["description"], "'-refund note")


if __name__ == "__main__":
    unittest.main()
