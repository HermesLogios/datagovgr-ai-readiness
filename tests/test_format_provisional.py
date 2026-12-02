"""Tests of the provisional mark of criterion Q6 in scripts/04_metadata_checks.py (DECISIONS.md #35, rule c):
a score that an archive with unknown content could raise is provisional, and a dataset without a score carries
no mark."""
import csv
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPLOAD = "https://data.gov.gr/dataset/11111111-2222-3333-4444-555555555555/resource/{}/download/{}"
PUBLISHED_TABLE = ROOT / "data" / "processed" / "metadata_checks_2026-10-24.csv"
RAISABLE = "; provisional, 1 archive(s) with unknown content could raise it"


def load_checks():
    """The script as a module, with its table of file types filled, as its own main function does."""
    spec = importlib.util.spec_from_file_location("metadata_checks_for_the_mark", ROOT / "scripts" / "04_metadata_checks.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.FILE_TYPES.update(module.load_file_types())
    return module


CHECKS = load_checks()


def uploaded(identifier: str, declared: str, name: str) -> dict:
    """A file uploaded on the portal, as the catalogue describes it."""
    return {"id": identifier, "format": declared, "name": name, "url": UPLOAD.format(identifier, name),
            "datastore_active": False}


def archive() -> dict:
    """A compressed archive whose name, format and address do not say what it holds."""
    return uploaded("z1", "ZIP", "archive.zip")


class ProvisionalMarkOfADataset(unittest.TestCase):
    def test_archive_alone_gives_no_score_and_no_mark(self):
        result = CHECKS.check_q6({"resources": [archive()]})
        self.assertEqual((result["q6_score"], result["q6_undetermined"], result["q6_provisional"]), (None, 1, False))

    def test_two_star_score_next_to_an_archive_is_provisional(self):
        result = CHECKS.check_q6({"resources": [uploaded("x1", "XLS", "table.xls"), archive()]})
        self.assertEqual((result["q6_score"], result["q6_provisional"]), (1, True))
        self.assertTrue(result["q6_reason"].endswith(RAISABLE))

    def test_one_star_score_next_to_an_archive_is_provisional(self):
        result = CHECKS.check_q6({"resources": [uploaded("p1", "PDF", "report.pdf"), archive()]})
        self.assertEqual((result["q6_score"], result["q6_provisional"]), (0, True))
        self.assertTrue(result["q6_reason"].endswith(RAISABLE))

    def test_three_star_score_next_to_an_archive_is_not_provisional(self):
        result = CHECKS.check_q6({"resources": [uploaded("c1", "CSV", "table.csv"), archive()]})
        self.assertEqual((result["q6_score"], result["q6_provisional"]), (2, False))


class ProvisionalMarkInThePublishedTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PUBLISHED_TABLE, encoding="utf-8-sig", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))
        cls.marked = {row["name"] for row in cls.rows if row["q6_provisional"] == "True"}

    def test_every_marked_dataset_has_a_score(self):
        unrated = sorted(row["name"] for row in self.rows if row["name"] in self.marked and row["q6_score"] == "")
        self.assertEqual(len(unrated), 0, f"marked without a score, for example {unrated[:3]}")

    def test_marked_datasets_are_those_whose_reason_says_so(self):
        worded = {row["name"] for row in self.rows if "; provisional, " in row["q6_reason"]}
        apart = sorted(self.marked ^ worded)
        self.assertEqual(len(apart), 0, f"mark and reason disagree, for example {apart[:3]}")

    def test_count_of_marked_datasets_in_the_first_snapshot(self):
        self.assertEqual(len(self.marked), 112)


if __name__ == "__main__":
    unittest.main()
