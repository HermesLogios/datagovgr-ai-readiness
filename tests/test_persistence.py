"""Tests of the rules of scripts/19_persistence.py: the kind of change of an address, the comparison of the resources
of a dataset between two snapshots, the proposed score of M7 under rules a to f, and a complete run on two small
snapshots."""
import csv
import gzip
import importlib.util
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_persistence():
    spec = importlib.util.spec_from_file_location("persistence", ROOT / "scripts" / "19_persistence.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PERSISTENCE = load_persistence()
CHECKS = PERSISTENCE.load_metadata_checks()
DATES = ("2026-10-24", "2026-11-25")
FILE_ID = "0f6a1c2e-3b4d-4e5f-8a9b-0c1d2e3f4a5b"
PORTAL_FILE = f"https://data.gov.gr/dataset/d1/resource/{FILE_ID}/download/"
SAMPLE = {"sample_id": "S90", "title": "Figures", "url": "https://data.gov.gr/dataset/d1"}
STABLE = {"m7_score": "2", "m7_reason": "permanent identifier and stable addresses: 1 uploaded on the portal"}
TOKEN = {"m7_score": "1", "m7_reason": "every resource through a changing address: 1 with a token"}


class HostTest(unittest.TestCase):
    def test_host_as_in_m7(self):
        self.assertEqual(PERSISTENCE.host_of("https://user@WWW.Example.org:8080/a.csv"), "example.org")
        self.assertEqual(PERSISTENCE.host_of("http://mts-portal.gr/a.xlsx"), "mts-portal.gr")
        self.assertEqual(PERSISTENCE.host_of(""), "")


class ChangeOfAddressTest(unittest.TestCase):
    def kind(self, old, new):
        return PERSISTENCE.change_of_address(CHECKS, old, new)

    def test_portal_file_with_another_file_name(self):
        self.assertEqual(self.kind(PORTAL_FILE + "old.csv", PORTAL_FILE + "new.csv"), PERSISTENCE.PORTAL_FILE_RENAMED)

    def test_portal_file_of_another_resource_path(self):
        other = f"https://data.gov.gr/dataset/d2/resource/{FILE_ID}/download/old.csv"
        self.assertEqual(self.kind(PORTAL_FILE + "old.csv", other), PERSISTENCE.OTHER_ADDRESS)

    def test_another_host(self):
        self.assertEqual(self.kind("https://mts.army.gr/a.xlsx", "https://mts-portal.gr/a.xlsx"), PERSISTENCE.OTHER_HOST)

    def test_another_address_on_the_same_host(self):
        self.assertEqual(self.kind("https://example.org/uploads/2026/05/a.pdf", "https://example.org/uploads/2026/09/a.pdf"),
                         PERSISTENCE.OTHER_ADDRESS)
        self.assertEqual(self.kind("http://example.org/a.csv", "https://example.org/a.csv"), PERSISTENCE.OTHER_ADDRESS)
        self.assertEqual(self.kind("https://example.org/a?layer=43", "https://example.org/a?layer=44"),
                         PERSISTENCE.OTHER_ADDRESS)
        self.assertEqual(self.kind("https://www.example.org/a.csv", "https://example.org/a.csv"), PERSISTENCE.OTHER_ADDRESS)


class CompareResourcesTest(unittest.TestCase):
    def compare(self, first, second):
        return PERSISTENCE.compare_resources(CHECKS, first, second)

    def test_same_address(self):
        counts = self.compare({"r1": ("data", "https://example.org/a.csv")}, {"r1": ("data", "https://example.org/a.csv")})
        self.assertEqual(counts[PERSISTENCE.SAME_ADDRESS], 1)
        self.assertFalse(PERSISTENCE.address_changed(counts))

    def test_record_created_again_at_a_new_address(self):
        counts = self.compare({"r1": ("data 2026", "https://example.org/get?fdl=1")},
                              {"r2": ("data 2026", "https://example.org/get?fdl=2")})
        self.assertEqual((counts[PERSISTENCE.RECREATED_NEW], counts[PERSISTENCE.ADDED], counts[PERSISTENCE.REMOVED]),
                         (1, 0, 0))
        self.assertTrue(PERSISTENCE.address_changed(counts))

    def test_record_created_again_at_the_same_address(self):
        counts = self.compare({"r1": ("data", "https://example.org/a.csv")}, {"r2": ("data", "https://example.org/a.csv")})
        self.assertEqual((counts[PERSISTENCE.RECREATED_SAME], counts[PERSISTENCE.ADDED]), (1, 0))
        self.assertFalse(PERSISTENCE.address_changed(counts))

    def test_removed_and_added(self):
        counts = self.compare({"r1": ("old data", "https://example.org/a.csv"), "r3": ("", "https://example.org/c.csv")},
                              {"r2": ("new data", "https://example.org/b.csv"), "r4": ("", "https://example.org/d.csv")})
        self.assertEqual((counts[PERSISTENCE.REMOVED], counts[PERSISTENCE.ADDED]), (2, 2))
        self.assertFalse(PERSISTENCE.address_changed(counts))

    def test_kept_at_another_host(self):
        counts = self.compare({"r1": ("data", "https://mts.army.gr/a.xlsx")}, {"r1": ("data", "https://mts-portal.gr/a.xlsx")})
        self.assertEqual(counts[PERSISTENCE.OTHER_HOST], 1)
        self.assertTrue(PERSISTENCE.address_changed(counts))


def changes(**counts):
    full = Counter({kind: 0 for kind in PERSISTENCE.CHANGES})
    full.update(counts)
    renamed = full.pop("renamed", 0)
    row = {"resources_first": 1, "resources_second": 1, **{kind: full[kind] for kind in PERSISTENCE.CHANGES},
           "renamed": "yes" if renamed else "no",
           "address_changed": "yes" if PERSISTENCE.address_changed(full) else "no"}
    return row, full


class ProposeTest(unittest.TestCase):
    def propose(self, check, **counts):
        row, full = changes(**counts)
        return PERSISTENCE.propose(SAMPLE, check, 2, row, full, DATES)

    def test_rule_a_lowers_a_two(self):
        row = self.propose(STABLE, other_host=1)
        self.assertEqual((row["proposed_score"], row["score_changed"]), (1, "yes"))
        self.assertIn("at most 1 (rule a)", row["reason"])

    def test_rule_a_confirms_a_one(self):
        row = self.propose(TOKEN, recreated_new_address=1)
        self.assertEqual((row["proposed_score"], row["score_changed"]), (1, "no"))
        self.assertIn("confirmed by the comparison", row["reason"])

    def test_rules_b_to_e_keep_the_score(self):
        for counts, rule in (({"recreated_same_address": 3}, "rule b"), ({"portal_file_renamed": 1}, "rule c"),
                             ({"removed_resources": 1}, "rule d"), ({"renamed": 1}, "rule e")):
            with self.subTest(rule=rule):
                row = self.propose(STABLE, **counts)
                self.assertEqual((row["proposed_score"], row["score_changed"]), (2, "no"))
                self.assertIn(rule, row["reason"])

    def test_added_resources_are_noted(self):
        row = self.propose(STABLE, added_resources=2)
        self.assertEqual(row["proposed_score"], 2)
        self.assertIn("resource added: 2", row["reason"])

    def test_rule_f_dataset_not_in_the_second_snapshot(self):
        row = PERSISTENCE.propose(SAMPLE, STABLE, None, None, None, DATES)
        self.assertEqual((row["proposed_score"], row["score_second"], row["address_changed"]), (2, "", ""))
        self.assertIn("rule f", row["reason"])

    def test_missing_score(self):
        with self.assertRaises(SystemExit):
            PERSISTENCE.propose(SAMPLE, {"m7_score": ""}, 2, *changes(), DATES)


def resource(identifier, name, address, bundle=False):
    record = {"id": identifier, "name": name, "url": address, "format": "CSV"}
    if bundle:
        record["downloadall_datapackage_hash"] = "abc"
    return record


def dataset(identifier, resources, name=None):
    return {"type": "dataset", "id": identifier, "name": name or f"dataset-{identifier}",
            "title": f"Dataset {identifier}", "organization": {"title": "Body"}, "resources": resources}


def write_snapshot(path, datasets):
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for record in datasets:
            handle.write(json.dumps(record) + "\n")


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class CompleteRunTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        base = Path(self.folder.name)
        self.raw, self.processed, self.out = base / "raw", base / "processed", base / "outputs"
        for folder in (self.raw, self.processed, self.out):
            folder.mkdir()
        for name, value in (("PROCESSED_DIR", self.processed), ("OUT_DIR", self.out),
                            ("SAMPLE_FILE", self.processed / "sample.csv")):
            self.addCleanup(setattr, PERSISTENCE, name, getattr(PERSISTENCE, name))
            setattr(PERSISTENCE, name, value)
        self.addCleanup(self.folder.cleanup)

        first = [
            dataset("d1", [resource("f1", "Data", PORTAL_FILE + "a.csv"),
                           resource("z1", "All files", "https://data.gov.gr/zip/1", bundle=True)]),
            dataset("d2", [resource("f2", "Data", "https://mts.army.gr/a.xlsx")]),
            dataset("d3", [resource("f3", "Data", "https://example.org/a.csv")]),
            dataset("d4", [resource("f4", "Data", "https://example.org/b.csv")], name="old-name"),
            dataset("d5", [resource("f5", "Data", "https://example.org/c.csv")], name="harvested"),
            dataset("d8", [resource("f8", "Data", "https://example.org/get?fdl=1")]),
        ]
        second = [
            dataset("d1", [resource("f1", "Data", PORTAL_FILE + "a.csv"),
                           resource("z2", "All files", "https://data.gov.gr/zip/2", bundle=True)]),
            dataset("d2", [resource("f2", "Data", "https://mts-portal.gr/a.xlsx")]),
            dataset("d3", [resource("g3", "data", "https://example.org/a.csv")]),
            dataset("d4", [resource("f4", "Data", "https://example.org/b.csv")], name="new-name"),
            dataset("d6", [resource("f6", "Data", "https://example.org/c.csv")], name="harvested"),
            dataset("d7", [resource("f7", "Data", "https://example.org/n.csv")]),
            dataset("d8", [resource("g8", "Data", "https://example.org/get?fdl=2")]),
        ]
        write_snapshot(self.raw / "catalog_2026-10-24.jsonl.gz", first)
        write_snapshot(self.raw / "catalog_2026-11-25.jsonl.gz", second)

        def checks(rows):
            return [dict(id=identifier, sample_id=sample_id, **values) for identifier, sample_id, values in rows]

        write_rows(self.processed / "metadata_checks_2026-10-24.csv", checks([
            ("d1", "S90", STABLE), ("d2", "S91", STABLE), ("d3", "S92", STABLE), ("d4", "", STABLE),
            ("d5", "", STABLE), ("d8", "S93", TOKEN)]))
        write_rows(self.processed / "metadata_checks_2026-11-25.csv", checks([
            ("d1", "S90", STABLE), ("d2", "S91", STABLE), ("d3", "S92", STABLE), ("d4", "", STABLE),
            ("d6", "", STABLE), ("d7", "", STABLE), ("d8", "S93", TOKEN)]))
        write_rows(self.processed / "sample.csv", [
            {"sample_id": sample_id, "id": identifier, "title": f"Dataset {identifier}",
             "url": f"https://data.gov.gr/dataset/dataset-{identifier}"}
            for sample_id, identifier in (("S90", "d1"), ("S91", "d2"), ("S92", "d3"), ("S93", "d8"))])

    def run_main(self):
        return PERSISTENCE.main(["--first", str(self.raw / "catalog_2026-10-24.jsonl.gz"),
                                 "--second", str(self.raw / "catalog_2026-11-25.jsonl.gz")])

    def test_run(self):
        self.assertEqual(self.run_main(), 0)
        with open(self.processed / "persistence_sample_2026-11-25.csv", encoding="utf-8-sig") as handle:
            sample = {row["sample_id"]: row for row in csv.DictReader(handle)}
        self.assertEqual({key: row["proposed_score"] for key, row in sample.items()},
                         {"S90": "2", "S91": "1", "S92": "2", "S93": "1"})
        self.assertEqual((sample["S90"]["same_address"], sample["S90"]["resources_first"]), ("1", "1"))
        self.assertEqual((sample["S91"]["other_host"], sample["S91"]["score_changed"]), ("1", "yes"))
        self.assertEqual(sample["S92"]["recreated_same_address"], "1")
        self.assertEqual((sample["S93"]["recreated_new_address"], sample["S93"]["score_second"]), ("1", "1"))
        with open(self.processed / "persistence_catalogue_2026-11-25.csv", encoding="utf-8-sig") as handle:
            catalogue = {row["id"]: row for row in csv.DictReader(handle)}
        self.assertEqual({key: row["presence"] for key, row in catalogue.items()},
                         {"d1": "both", "d2": "both", "d3": "both", "d4": "both", "d5": "first snapshot only",
                          "d6": "second snapshot only", "d7": "second snapshot only", "d8": "both"})
        self.assertEqual((catalogue["d4"]["renamed"], catalogue["d4"]["name_second"]), ("yes", "new-name"))
        self.assertEqual((catalogue["d5"]["same_name_other_id"], catalogue["d6"]["same_name_other_id"]), ("d6", "d5"))
        self.assertEqual((catalogue["d7"]["resources_second"], catalogue["d7"]["score_first"]), ("1", ""))
        self.assertEqual(catalogue["d1"]["added_resources"], "0")
        summary = (self.out / "persistence_2026-11-25" / "summary.md").read_text(encoding="utf-8")
        self.assertIn("# Persistent identifier (M7) with the second snapshot, 2026-10-24 and 2026-11-25", summary)
        self.assertIn("| same resource, another host | a: at most 1 | 1 | 1 |", summary)
        self.assertIn("| renamed: same identifier, another name (rule e) | 1 |", summary)
        self.assertIn("| of these, created again under the same name with a new identifier | 1 |", summary)
        self.assertIn("| 1 | 1 | 1 | 2 |", summary)

    def test_second_snapshot_must_be_later(self):
        with self.assertRaises(SystemExit):
            PERSISTENCE.main(["--first", str(self.raw / "catalog_2026-11-25.jsonl.gz"),
                              "--second", str(self.raw / "catalog_2026-10-24.jsonl.gz")])

    def test_metadata_checks_of_the_second_snapshot_are_needed(self):
        (self.processed / "metadata_checks_2026-11-25.csv").unlink()
        with self.assertRaises(SystemExit):
            self.run_main()


if __name__ == "__main__":
    unittest.main()
