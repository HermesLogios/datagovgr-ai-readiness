"""Tests of scripts/23_mqa_comparison.py: the matching of the datasets of data.europa.eu with the records of the
snapshot, the causes of the differences of the final score, and the reading of the MQA report of the catalogue."""
import importlib.util
import os
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_comparison():
    spec = importlib.util.spec_from_file_location("mqa_comparison", ROOT / "scripts" / "23_mqa_comparison.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CMP = load_comparison()
BASE = CMP.DATASET_BASE
WHEN = "2026-11-18T10:00:00Z"
CHECKER = CMP.mqa.BASIS_CHECKER
NO_CHECK = CMP.mqa.BASIS_NO_CHECK
PAGE = CMP.mqa.BASIS_PORTAL_PAGE
INVALID = CMP.mqa.BASIS_INVALID


def ours(record_id="d1", name="figures", **changes):
    """A row of mqa_records: dataset 6.0, one distribution of 7.0, final 6.5."""
    row = {"id": record_id, "name": name, "kind": "dataset", "title": "Figures", "dataset_score": "6.0000",
           "final": "6.5000", "distributions": "1", "distribution_mean": "7.0000", "services": "0",
           "address_services": "0", "described_services": "0", "match_keys": f"{record_id}|{name}",
           "landing_pages": f"https://data.gov.gr/dataset/{name}"}
    row.update({"ds_" + key: "1" for key in CMP.METRICS})
    row.update(changes)
    return row


def measured(final, dataset=6.0, **unmet):
    """Measurements of data.europa.eu for one dataset of the current methodology."""
    values = {"finalScore": (repr(final), WHEN), "scoring": (repr(dataset), WHEN)}
    for key, metric in CMP.METRICS.items():
        values[metric] = ("false" if key in unmet else "true", WHEN)
    return values


def open_files():
    """Paths of the files that the process holds open, where the system lists them; None elsewhere."""
    folder = "/proc/self/fd"
    if not os.path.isdir(folder):
        return None
    found = set()
    for name in os.listdir(folder):
        try:
            found.add(os.path.realpath(os.readlink(os.path.join(folder, name))))
        except OSError:
            continue
    return found


def bases(access=None, download=None):
    return {"access": Counter(access or {}), "download": Counter(download or {})}


def compare(row, final, dataset=6.0, test_bases=None, later=None, **unmet):
    address = BASE + row["id"]
    test_bases = test_bases or bases({(CHECKER, "passed"): 1}, {(CHECKER, "passed"): 1})
    return CMP.compare_record(row, (address, "id"), {address: measured(final, dataset, **unmet)}, later or {},
                              {row["id"]: test_bases})


class MatchTest(unittest.TestCase):
    def official(self, address, identifiers="", landing=""):
        return {"dataset": address, "identifiers": identifiers, "landing_pages": landing}

    def test_match_by_identifier_other_key_and_landing_page(self):
        rows = [ours("d1", "one"), ours("d2", "two"), ours("d3", "three", landing_pages="https://example.org/three")]
        datasets = [self.official(BASE + "d1"), self.official(BASE + "x", identifiers="two"),
                    self.official(BASE + "y", landing="https://example.org/three/")]
        found, methods = CMP.match(rows, datasets, {})
        self.assertEqual({key: value[1] for key, value in found.items()},
                         {"d1": "id", "d2": "other key", "d3": "landing page"})
        self.assertEqual(methods, Counter({"id": 1, "other key": 1, "landing page": 1}))

    def test_key_shared_by_two_records_matches_none(self):
        rows = [ours("d1", "one", match_keys="d1|one|shared"), ours("d2", "two", match_keys="d2|two|shared")]
        found, methods = CMP.match(rows, [self.official(BASE + "x", identifiers="shared")], {})
        self.assertEqual(found, {})
        self.assertEqual(methods, Counter({"none": 1}))

    def test_measurement_of_the_current_methodology_wins(self):
        rows = [ours("d1", "one")]
        older, newer = BASE + "old", BASE + "new"
        measurements = {older: {"scoring": ("6.0", WHEN)}, newer: {"finalScore": ("6.0", WHEN)}}
        datasets = [self.official(older, identifiers="d1"), self.official(newer, identifiers="d1")]
        found, _ = CMP.match(rows, datasets, measurements)
        self.assertEqual(found["d1"][0], newer)


class CausesTest(unittest.TestCase):
    def test_same_score(self):
        self.assertEqual(compare(ours(), 6.5)["cause"], CMP.CAUSE_SAME)

    def test_changed_after_the_snapshot(self):
        later = {"d1": type("Later", (), {"final": 6.0})()}
        result = compare(ours(), 6.0, later=later)
        self.assertEqual((result["cause"], result["later_final"]), (CMP.CAUSE_LATER, "6.0000"))

    def test_addresses_written_alone(self):
        row = ours(services="1", address_services="1", final="4.3333")
        self.assertEqual(compare(row, 6.5)["cause"], CMP.CAUSE_ADDRESSES)

    def test_indicators_of_the_dataset(self):
        result = compare(ours(), 6.25, dataset=5.5, contact_point=True)
        self.assertEqual(result["cause"], CMP.CAUSE_DATASET)
        self.assertEqual(result["differing_indicators"], "contact_point")

    def test_endpoint_test_of_a_described_data_service(self):
        row = ours(services="1", described_services="1", final=f"{(6 + 7 + 2.25) / 3:.4f}")
        self.assertEqual(compare(row, (6 + 7 + 2.5) / 3)["cause"], CMP.CAUSE_ENDPOINTS)

    def test_endpoint_test_and_accessibility_test(self):
        row = ours(services="1", described_services="1", final=f"{(6 + 6.75 + 2.25) / 3:.4f}",
                   distribution_mean="6.7500")
        test_bases = bases({(NO_CHECK, "failed"): 1}, {(CHECKER, "passed"): 1})
        self.assertEqual(compare(row, (6 + 7 + 2.5) / 3, test_bases=test_bases)["cause"], CMP.CAUSE_ENDPOINTS_TESTS)

    def test_accessibility_test_failed_here(self):
        row = ours(final="6.3750", distribution_mean="6.7500")
        test_bases = bases({(NO_CHECK, "failed"): 1}, {(CHECKER, "passed"): 1})
        result = compare(row, 6.5, test_bases=test_bases)
        self.assertEqual(result["cause"], CMP.CAUSE_TESTS_FAILED)
        self.assertEqual(result["eu_distribution_mean"], "7.0000")

    def test_accessibility_test_passed_here(self):
        test_bases = bases({(PAGE, "passed"): 1}, {(PAGE, "passed"): 1})
        self.assertEqual(compare(ours(), 6.375, test_bases=test_bases)["cause"], CMP.CAUSE_TESTS_PASSED)

    def test_invalid_address_counted_at_data_europa_eu(self):
        row = ours(final="5.8750", distribution_mean="5.7500")
        test_bases = bases({(INVALID, "failed"): 1}, {(CHECKER, "passed"): 1})
        self.assertEqual(compare(row, 6.5, test_bases=test_bases)["cause"], CMP.CAUSE_INVALID)

    def test_more_than_invalid_addresses_can_add_is_other(self):
        row = ours(final="5.0000", distribution_mean="4.0000")
        test_bases = bases({(INVALID, "failed"): 1}, {(CHECKER, "passed"): 1})
        self.assertEqual(compare(row, 6.0, test_bases=test_bases)["cause"], CMP.CAUSE_OTHER)

    def test_difference_that_no_cause_explains(self):
        self.assertEqual(compare(ours(), 6.55)["cause"], CMP.CAUSE_OTHER)

    def test_previous_methodology_and_no_pair(self):
        row = ours()
        address = BASE + "d1"
        result = CMP.compare_record(row, (address, "id"), {address: {"scoring": ("6.0", WHEN)}}, {},
                                    {"d1": bases()})
        self.assertEqual((result["eu_method"], result["cause"]), ("previous methodology", ""))
        alone = CMP.compare_record(row, None, {}, {}, {"d1": bases()})
        self.assertEqual((alone["match"], alone["eu_method"]), ("none", ""))


class TestsCauseTest(unittest.TestCase):
    def test_units_must_be_whole_tests(self):
        test_bases = bases({(NO_CHECK, "failed"): 2})
        self.assertIsNone(CMP.tests_cause(0.1, 1, test_bases))
        self.assertEqual(CMP.tests_cause(0.5, 1, test_bases), CMP.CAUSE_TESTS_FAILED)
        self.assertIsNone(CMP.tests_cause(0.75, 1, test_bases))

    def test_described_cause_counts_every_endpoint(self):
        groups = 3
        self.assertEqual(CMP.described_cause(0.25 * 2 / 4 / groups, 1, 4, bases()), CMP.CAUSE_ENDPOINTS)


class ReportTest(unittest.TestCase):
    def test_totals_and_coverage(self):
        from openpyxl import Workbook
        book = Workbook()
        sheet = book.active
        for row in (["Rating", 5.86], ["Datasets", 15467, "Distributions", 36661, "Data service metrics", 1974],
                    ["Dataset metrics"], ["Indicator", "Weight", "Coverage"], ["Title", 1, 100],
                    ["Contact point", 0.5, 44.4], ["Distribution metrics"], ["Access URL available", 1, 99.9],
                    ["Data service metrics"], ["Endpoint URL", 1, 100], ["Landing page status code", 0.25, "-"]):
            sheet.append(row)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.xlsx"
            book.save(path)
            report = CMP.read_report(path)
            # The report is closed after reading: an open file cannot be removed on Windows.
            held = open_files()
            if held is not None:
                self.assertNotIn(os.path.realpath(path), held)
            os.remove(path)
            self.assertFalse(path.exists())
        self.assertEqual(report["totals"], {"rating": 5.86, "Datasets": 15467.0, "Distributions": 36661.0,
                                            "Data service metrics": 1974.0})
        self.assertEqual(report["coverage"]["dataset"], {"title": 100.0, "contact_point": 44.4})
        self.assertEqual(report["coverage"]["distribution"], {"access_url": 99.9})
        self.assertEqual(report["coverage"]["data service"], {"endpoint_url": 100.0, "landing_page_test": None})


if __name__ == "__main__":
    unittest.main()
