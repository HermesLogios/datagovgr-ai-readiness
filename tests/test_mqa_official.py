"""Tests of scripts/22_mqa_official.py without requests: the split of the listing into parts within the limits of the
endpoint, the string literals of the queries, the reading of a SPARQL JSON answer and a complete run against a
simulated endpoint that writes the files and prints no value."""
import contextlib
import csv
import gzip
import importlib.util
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load_official():
    spec = importlib.util.spec_from_file_location("mqa_official", ROOT / "scripts" / "22_mqa_official.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


OFF = load_official()
BASE = OFF.DATASET_BASE


class SimulatedStore:
    """Answers the queries of the script from a list of dataset addresses, like the endpoint would."""

    def __init__(self, identifiers, limit=3):
        self.addresses = [BASE + item for item in identifiers]
        self.limit = limit
        self.queries = []

    def matching(self, query):
        exact = re.search(r'FILTER\(STR\(\?ds\) = "([^"]*)"\)', query)
        if exact:
            return [a for a in self.addresses if a == exact.group(1)]
        start = re.search(r'FILTER\(SUBSTR\(STR\(\?ds\), \d+, (\d+)\) = "([^"]*)"\)', query)
        if start:
            size, text = int(start.group(1)), start.group(2)
            return [a for a in self.addresses if a[len(BASE):len(BASE) + size] == text]
        return list(self.addresses)

    def run(self, query):
        self.queries.append(query)
        if "COUNT(DISTINCT ?ds) AS ?n) WHERE { <" in query and "GROUP BY" not in query:
            return [{"n": (str(len(self.addresses)), "")}]
        if "GROUP BY ?p" in query:
            size = int(re.search(r"BIND\(SUBSTR\(STR\(\?ds\), \d+, (\d+)\) AS \?p\)", query).group(1))
            groups = {}
            for address in self.matching(query):
                key = address[len(BASE):len(BASE) + size]
                groups[key] = groups.get(key, 0) + 1
            return [{"p": (key, ""), "n": (str(count), "")} for key, count in groups.items()]
        if "SELECT DISTINCT ?ds" in query:
            return [{"ds": (address, "")} for address in sorted(self.matching(query))]
        listed = re.findall(r"<(" + re.escape(BASE) + r"[^>]*)>", query)
        if "?identifier ?landing" in query:
            return [{"ds": (a, ""), "identifier": (a[len(BASE):], ""), "landing": ("https://data.gov.gr/dataset/x", "")}
                    for a in listed]
        return [{"ds": (a, ""), "metric": ("https://piveau.eu/ns/voc#titleAvailability", ""),
                 "value": ("true", "http://www.w3.org/2001/XMLSchema#boolean"),
                 "generated": ("2026-11-20T10:00:00Z", "")} for a in listed]


class PartsTest(unittest.TestCase):
    def test_parts_respect_the_limit_and_cover_every_address_once(self):
        store = SimulatedStore(["gis-a1", "gis-a2", "gis-b1", "gis-b2", "gis-b3", "g", "a1", "b1"])
        with mock.patch.object(OFF, "PART_LIMIT", 2):
            parts = OFF.plan_parts(store.run)
            listed = []
            for prefix, count, exact in parts:
                rows = store.run(OFF.list_query(prefix, exact))
                self.assertEqual(len(rows), count)
                self.assertLessEqual(count, 3)
                listed.extend(row["ds"][0] for row in rows)
        self.assertEqual(sorted(listed), sorted(store.addresses))
        self.assertIn(("g", 1, True), parts)

    def test_literal_escapes_quotes_and_backslashes(self):
        self.assertEqual(OFF.literal('a"b\\c'), '"a\\"b\\\\c"')

    def test_part_filter(self):
        self.assertEqual(OFF.part_filter("gis-"), 'FILTER(SUBSTR(STR(?ds), 35, 4) = "gis-")')
        self.assertEqual(OFF.part_filter("g", exact=True), f'FILTER(STR(?ds) = "{BASE}g")')


class AnswerTest(unittest.TestCase):
    def test_bindings_keep_value_and_datatype(self):
        answer = {"results": {"bindings": [{"value": {"type": "literal", "value": "true",
                                                      "datatype": "http://www.w3.org/2001/XMLSchema#boolean"}}]}}
        self.assertEqual(OFF.bindings(answer), [{"value": ("true", "http://www.w3.org/2001/XMLSchema#boolean")}])

    def test_local_name(self):
        self.assertEqual(OFF.local_name("https://piveau.eu/ns/voc#finalScore"), "finalScore")
        self.assertEqual(OFF.local_name("http://www.w3.org/2001/XMLSchema#double"), "double")


class RunTest(unittest.TestCase):
    def test_complete_run_writes_the_files_and_prints_no_value(self):
        store = SimulatedStore(["a1", "a2", "b1"])
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(OFF, "RAW_DIR", Path(tmp)), \
                mock.patch.object(OFF.Endpoint, "run", lambda self, query: store.run(query)), \
                mock.patch.object(OFF, "download_report", lambda session, folder: []):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(OFF.main(), 0)
            folder = next(Path(tmp).iterdir())
            with gzip.open(folder / "measurements.csv.gz", "rt", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            with open(folder / "datasets.csv", encoding="utf-8-sig") as handle:
                datasets = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["metric"], "titleAvailability")
        self.assertEqual(rows[0]["datatype"], "boolean")
        self.assertEqual(manifest["datasets"], 3)
        self.assertEqual(set(manifest["files"]), {"datasets.csv", "measurements.csv.gz"})
        self.assertEqual([row["identifiers"] for row in datasets], ["a1", "a2", "b1"])
        self.assertNotIn("true", output.getvalue())


if __name__ == "__main__":
    unittest.main()
