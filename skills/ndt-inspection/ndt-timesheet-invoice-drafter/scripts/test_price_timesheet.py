import csv
import hashlib
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import price_timesheet as pt

TS_HEADER = "line_id,date,category,item,quantity,unit,resource,ref,approved\n"
RATE_HEADER = "item,unit,rate,currency,valid_from,valid_to,po_line,min_qty\n"

RATES = (
    "TECH-L2,hour,30.00,USD,2026-01-01,2026-12-31,10,\n"
    "TECH-L2-OT,hour,45.00,USD,2026-01-01,2026-12-31,11,\n"
    "RT-FILM-10X48,sheet,4.50,USD,2026-01-01,2026-12-31,20,\n"
    "RT-CAMERA,day,120.00,USD,2026-01-01,2026-12-31,30,1\n"
    "PENETRANT-CAN,each,8.00,USD,2026-01-01,2026-06-30,40,\n"
)


class PriceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_price(self, timesheet, rates=RATES, *extra, header=TS_HEADER):
        (self.dir / "ts.csv").write_text(header + timesheet, encoding="utf-8")
        (self.dir / "rates.csv").write_text(RATE_HEADER + rates, encoding="utf-8")
        out = self.dir / "priced.csv"
        argv = ["--timesheet", str(self.dir / "ts.csv"), "--rates", str(self.dir / "rates.csv"), "--out", str(out), *extra]
        with redirect_stdout(io.StringIO()):
            summary = pt.main(argv)
        with open(out, newline="", encoding="utf-8-sig") as fh:
            return summary, {r["line_id"]: r for r in csv.DictReader(fh)}

    def test_prices_each_category_from_the_rate_card(self):
        s, rows = self.run_price(
            "a,2026-03-02,manpower,TECH-L2,8,hour,A Tech,TS1,yes\n"
            "b,2026-03-02,rt film,RT-FILM-10X48,60,sheet,,FS1,yes\n"
            "c,2026-03-02,equipment,RT-CAMERA,1,day,CAM-7,EQ1,yes\n"
        )
        self.assertEqual(rows["a"]["amount"], "240.00")
        self.assertEqual(rows["b"]["amount"], "270.00")
        self.assertEqual(rows["c"]["amount"], "120.00")
        self.assertEqual(s["draft_subtotal_by_currency"], {"USD": "630.00"})
        self.assertEqual(s["by_category"]["manpower"], {"USD": "240.00"})
        self.assertTrue(s["coverage_ok"])

    def test_unrated_unit_mismatch_and_expired_lines_are_held_not_estimated(self):
        s, rows = self.run_price(
            "a,2026-03-02,,UNKNOWN-ITEM,1,hour,,,yes\n"
            "b,2026-03-02,,TECH-L2,1,day,,,yes\n"
            "c,2026-09-01,,PENETRANT-CAN,10,each,,,yes\n"
        )
        self.assertEqual(rows["a"]["status"], pt.NO_RATE)
        self.assertEqual(rows["b"]["status"], pt.UNIT)
        self.assertEqual(rows["c"]["status"], pt.VALIDITY)
        for line in "abc":
            self.assertEqual(rows[line]["amount"], "")
        self.assertEqual(s["draft_subtotal_by_currency"], {})
        self.assertEqual(s["held_lines"], 3)

    def test_overtime_is_never_inferred_from_normal_rate(self):
        _, rows = self.run_price("a,2026-03-02,,TECH-L2-OT,2,hour,,,yes\n")
        self.assertEqual(rows["a"]["amount"], "90.00")
        self.assertEqual(rows["a"]["po_line"], "11")

    def test_conflicting_overlapping_rates_are_ambiguous(self):
        rates = RATES + "TECH-L2,hour,33.00,USD,2026-06-01,2026-12-31,10,\n"
        _, rows = self.run_price("a,2026-07-01,,TECH-L2,1,hour,,,yes\n", rates)
        self.assertEqual(rows["a"]["status"], pt.AMBIGUOUS)

    def test_identical_overlapping_rates_are_not_ambiguous(self):
        rates = RATES + "TECH-L2,hour,30.00,USD,2026-06-01,2026-12-31,10,\n"
        _, rows = self.run_price("a,2026-07-01,,TECH-L2,1,hour,,,yes\n", rates)
        self.assertEqual(rows["a"]["status"], pt.PRICED)

    def test_minimum_quantity_is_applied_and_noted(self):
        rates = "TECH-L2,hour,30.00,USD,,,10,4\n"
        _, rows = self.run_price("a,2026-03-02,,TECH-L2,2,hour,,,yes\n", rates)
        self.assertEqual(rows["a"]["billed_quantity"], "4")
        self.assertEqual(rows["a"]["amount"], "120.00")
        self.assertIn("minimum billable quantity", rows["a"]["note"])

    def test_rounding_is_half_up_per_line(self):
        rates = "TECH-L2,hour,10.005,USD,,,10,\n"
        _, rows = self.run_price("a,2026-03-02,,TECH-L2,1,hour,,,yes\n", rates)
        self.assertEqual(rows["a"]["amount"], "10.01")

    def test_unapproved_lines_are_held_when_approval_column_exists(self):
        s, rows = self.run_price("a,2026-03-02,,TECH-L2,8,hour,,,no\nb,2026-03-03,,TECH-L2,8,hour,,,signed\n")
        self.assertEqual(rows["a"]["status"], pt.NOT_APPROVED)
        self.assertEqual(rows["b"]["status"], pt.PRICED)
        self.assertTrue(s["approval_checked"])

    def test_missing_approval_column_is_stated_not_assumed(self):
        s, rows = self.run_price("a,2026-03-02,,TECH-L2,8,hour,,\n", header="line_id,date,category,item,quantity,unit,resource,ref\n")
        self.assertEqual(rows["a"]["status"], pt.PRICED)
        self.assertFalse(s["approval_checked"])
        self.assertTrue(any("sign-off was not checked" in n for n in s["notes"]))

    def test_possible_duplicates_are_held(self):
        _, rows = self.run_price(
            "a,2026-03-02,,TECH-L2,8,hour,A Tech,TS1,yes\n"
            "b,2026-03-02,,TECH-L2,8,hour,A Tech,TS1,yes\n"
        )
        self.assertEqual(rows["a"]["status"], pt.DUPLICATE)
        self.assertEqual(rows["b"]["status"], pt.DUPLICATE)

    def test_data_issues_are_reported_not_repaired(self):
        s, rows = self.run_price(
            "a,31/03/2026,,TECH-L2,8,hour,,,yes\n"
            "b,2026-03-02,,TECH-L2,eight,hour,,,yes\n"
            "c,2026-03-02,,TECH-L2,-2,hour,,,yes\n"
            "d,2026-03-02,,TECH-L2,,hour,,,yes\n"
        )
        for line in "abcd":
            self.assertEqual(rows[line]["status"], pt.ISSUE)
        self.assertEqual(s["data_issue_lines"], 4)
        self.assertTrue(s["coverage_ok"])

    def test_po_check_reports_excess_without_trimming_lines(self):
        s, rows = self.run_price(
            "a,2026-03-02,,TECH-L2,100,hour,,,yes\n", RATES, "--po-value", "5000", "--billed-to-date", "2500"
        )
        check = s["po_check"]
        self.assertEqual(check["remaining_before_draft"], "2500")
        self.assertEqual(check["draft_subtotal"], "3000.00")
        self.assertEqual(check["draft_exceeds_po_by"], "500.00")
        self.assertEqual(rows["a"]["amount"], "3000.00")

    def test_mixed_currencies_are_flagged(self):
        rates = "TECH-L2,hour,30.00,USD,,,10,\nRT-FILM-10X48,sheet,4.00,EUR,,,20,\n"
        s, _ = self.run_price("a,2026-03-02,,TECH-L2,1,hour,,,yes\nb,2026-03-02,,RT-FILM-10X48,1,sheet,,,yes\n", rates)
        self.assertIn("more than one currency", s["warning"])

    def test_formula_like_text_is_neutralised_but_numbers_are_not(self):
        _, rows = self.run_price('a,2026-03-02,,TECH-L2,8,hour,"=CMD()",@x,yes\n')
        self.assertEqual(rows["a"]["resource"], "'=CMD()")
        self.assertEqual(rows["a"]["ref"], "'@x")
        self.assertEqual(rows["a"]["amount"], "240.00")

    def test_sources_are_never_modified_or_overwritten(self):
        self.run_price("a,2026-03-02,,TECH-L2,8,hour,,,yes\n")
        before = hashlib.sha256((self.dir / "ts.csv").read_bytes()).hexdigest()
        with self.assertRaises(SystemExit):
            pt.main(["--timesheet", str(self.dir / "ts.csv"), "--rates", str(self.dir / "rates.csv"), "--out", str(self.dir / "ts.csv"), "--force"])
        with self.assertRaises(SystemExit):
            self.run_price("a,2026-03-02,,TECH-L2,8,hour,,,yes\n")  # worksheet exists, no --force
        self.assertEqual(before, hashlib.sha256((self.dir / "ts.csv").read_bytes()).hexdigest())

    def test_bad_rate_card_rows_are_reported(self):
        s, _ = self.run_price("a,2026-03-02,,TECH-L2,8,hour,,,yes\n", RATES + "BAD,hour,abc,USD,,,10,\n")
        self.assertEqual(len(s["rate_card_problems"]), 1)


if __name__ == "__main__":
    unittest.main()
