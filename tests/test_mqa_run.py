"""Tests of scripts/21_mqa.py: the keys for the comparison with data.europa.eu, the landing page, and a complete run on a
small snapshot that writes the tables and the summary, with the datasets of the sample next to their readiness group."""
import contextlib
import csv
import gzip
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
LICENCE = "http://publications.europa.eu/resource/authority/licence/CC_BY_4_0"
PUBLIC = "http://publications.europa.eu/resource/authority/access-right/PUBLIC"


def load_run():
    spec = importlib.util.spec_from_file_location("mqa_run", ROOT / "scripts" / "21_mqa.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUN = load_run()


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def reference_folder(folder: Path) -> None:
    write(folder / "eu_file_type.csv", ["code", "label_en", "uri"], [["CSV", "CSV", "u"], ["WMS_SRVC", "WMS", "u"]])
    write(folder / "mqa_machine_readable.csv", ["code", "uri"], [["CSV", "u"]])
    write(folder / "mqa_non_proprietary.csv", ["code", "uri"], [["CSV", "u"]])
    write(folder / "eu_licence.csv", ["code", "label_en", "uri"], [["CC_BY_4_0", "", LICENCE]])
    write(folder / "eu_access_right.csv", ["code", "label_en", "uri"], [["PUBLIC", "", PUBLIC]])
    write(folder / "iana_media_types.csv", ["media_type", "registry"], [["text/csv", "text"]])


def record(name, **changes):
    data = {
        "id": "id-" + name, "name": name, "type": "dataset", "title": "Title " + name, "notes": "Text",
        "tags": [{"name": "t"}], "organization": {"id": "o1", "title": "Organisation"}, "access_rights": PUBLIC,
        "resources": [{"id": "r-" + name, "name": "File", "url": "https://example.org/f.csv",
                       "access_url": "https://example.org/f.csv", "download_url": "https://example.org/f.csv",
                       "format": "CSV", "license": LICENCE, "archiver": {"is_broken": False},
                       "access_services": [{"uri": ""}]}],
    }
    data.update(changes)
    return data


class KeysTest(unittest.TestCase):
    def test_match_keys_hold_the_candidates_of_the_identifier(self):
        rec = record("x", extras=[{"key": "guid", "value": "x-guid"}, {"key": "harvest_source_id", "value": "s"}])
        self.assertEqual(RUN.match_keys(rec), "id-x|x|x-guid")

    def test_landing_page_from_the_field_or_the_portal(self):
        self.assertEqual(RUN.landing_pages(record("x")), "https://data.gov.gr/dataset/x")
        self.assertEqual(RUN.landing_pages(record("x", landing_page=["https://example.org/p"])), "https://example.org/p")


class CompressedTableTest(unittest.TestCase):
    def test_two_writes_give_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / "a.csv.gz", Path(tmp) / "b.csv.gz"]
            for path in paths:
                RUN.write_csv(path, ["name"], [{"name": "x"}], compressed=True)
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())


class CompleteRunTest(unittest.TestCase):
    def test_run_writes_tables_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "reference").mkdir()
            reference_folder(tmp / "reference")
            snapshot = tmp / "catalog_2026-10-24.jsonl.gz"
            datastore = dict(record("d")["resources"][0], id="r-d", datastore_active=True)
            linked = dict(record("e")["resources"][0], id="r-e",
                          access_services=[{"uri": "https://data.gov.gr/data-service/b"}])
            records = [record("a"), record("b", type="data-service", resources=[],
                                           endpoint_url=["https://example.org/api"]),
                       record("c", resources=[], notes="   "), record("d", resources=[datastore]),
                       record("e", resources=[linked])]
            with gzip.open(snapshot, "wt", encoding="utf-8") as handle:
                for item in records:
                    handle.write(json.dumps(item) + "\n")
            write(tmp / "sample.csv", ["sample_id", "id", "name", "title"], [["S01", "id-a", "a", "Title a"]])
            write(tmp / "assessment.csv", ["sample_id", "readiness_group"], [["S01", "Almost ready"]])
            with mock.patch.object(RUN, "PROCESSED_DIR", tmp / "processed"), \
                    mock.patch.object(RUN, "OUT_DIR", tmp / "outputs"), \
                    mock.patch.object(RUN, "SAMPLE_FILE", tmp / "sample.csv"), \
                    mock.patch.object(RUN, "ASSESSMENT_FILE", tmp / "assessment.csv"):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    code = RUN.main(["--snapshot", str(snapshot), "--reference", str(tmp / "reference")])
            self.assertEqual(code, 0)
            with open(tmp / "processed" / "mqa_records_2026-10-24.csv", encoding="utf-8-sig") as handle:
                rows = list(csv.DictReader(handle))
            with gzip.open(tmp / "processed" / "mqa_distributions_2026-10-24.csv.gz", "rt", encoding="utf-8") as handle:
                distributions = list(csv.DictReader(handle))
            summary = (tmp / "outputs" / "mqa_2026-10-24" / "summary.md").read_text(encoding="utf-8")
            document = json.loads((tmp / "outputs" / "mqa_2026-10-24" / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual([row["kind"] for row in rows], ["dataset", "data-service", "dataset", "dataset", "dataset"])
        self.assertEqual(rows[0]["services"], "0")
        self.assertEqual(rows[2]["ds_description"], "1")
        self.assertEqual([(row["services"], row["address_services"], row["described_services"]) for row in rows[3:]],
                         [("1", "0", "1"), ("1", "0", "1")])
        self.assertEqual(rows[3]["service_mean"], "2.2500")
        self.assertEqual(len(distributions), 3)
        self.assertEqual(distributions[0]["access_url_test_basis"], "link checker of the portal")
        self.assertIn("| S01 | [Title a](https://data.gov.gr/dataset/a) |", summary)
        self.assertIn("Almost ready", summary)
        self.assertIn("| DataStore of the portal | 1 | 1 |", summary)
        self.assertIn("| data service of the portal | 1 | 1 |", summary)
        self.assertEqual(len(document["effects"]), 6)
        self.assertEqual(document["options"]["embedded_services"], True)
        self.assertEqual(document["options"]["described_services"], True)
        self.assertIn("SHA-256", output.getvalue())

    def test_missing_reference_lists_stop_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                code = RUN.main(["--snapshot", "data/raw/catalog_2026-10-24.jsonl.gz", "--reference", tmp])
        self.assertEqual(code, 1)
        self.assertIn("20_mqa_reference.py", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
