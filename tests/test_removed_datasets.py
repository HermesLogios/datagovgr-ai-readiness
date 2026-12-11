"""Tests of scripts/24_removed_datasets.py: the reading of a title, of the origin and of the resources of a dataset,
the reading of the answers of the portal, the proposed reason, the check of the portal on a local stand-in, and
complete runs on two small snapshots."""
import csv
import gzip
import importlib.util
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LOCAL_ADDRESSES = {"NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost"}


def load_removed():
    spec = importlib.util.spec_from_file_location("removed_datasets", ROOT / "scripts" / "24_removed_datasets.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REMOVED = load_removed()
CHECKS = REMOVED.load_metadata_checks()
OLD_NAME, NEW_NAME = next(iter(REMOVED.SUCCESSORS.items()))
FILE_ID = "0f6a1c2e-3b4d-4e5f-8a9b-0c1d2e3f4a5b"
ACTIVE_BODY = json.dumps({"success": True, "result": {"id": "d11", "name": "page-d11", "state": "active",
                                                      "private": False}})
FORBIDDEN_BODY = json.dumps({"success": False, "error": {"__type": "Authorization Error",
                                                         "message": "Access denied: User  not authorized to read package"}})
NOT_FOUND_BODY = json.dumps({"success": False, "error": {"__type": "Not Found Error", "message": "Not found"}})


def record(identifier, title, organisation, kind="dataset", name=None, urls=(), harvest="", migrated=False,
           created="2026-06-30T10:00:00"):
    tags = [{"name": CHECKS.MIGRATION_KEYWORD, "display_name": CHECKS.MIGRATION_KEYWORD}] if migrated else []
    extras = [{"key": "harvest_source_title", "value": harvest}] if harvest else []
    resources = [{"id": f"{identifier}-r{number}", "name": f"File {number}", "url": url, "format": "CSV"}
                 for number, url in enumerate(urls, start=1)]
    return {"type": kind, "id": identifier, "name": name or f"page-{identifier}", "title": title,
            "organization": {"title": organisation}, "tags": tags, "extras": extras, "resources": resources,
            "theme": ["http://publications.europa.eu/resource/authority/data-theme/GOVE"],
            "metadata_created": created, "metadata_modified": "2026-07-02T10:00:00",
            "tracking_summary": {"total": 7, "recent": 1}}


def answer(status, body=None, error=""):
    item = {"id": "d1", "http_status": status, "body": body}
    if error:
        item["error"] = error
    return item


def facts(**values):
    row = {"portal_status": REMOVED.NOT_CHECKED, "trace_a": "", "trace_b": "", "trace_c_new": "",
           "trace_c_existing": "", "trace_c_other_organisations": "", "trace_d": "", "origin": "published",
           "harvest_source": "",
           "removed_same_organisation": 1, "removed_same_source": 0, "organisation": "Body"}
    row.update(values)
    return row


class TitleTest(unittest.TestCase):
    def test_accents_case_and_spaces_do_not_count(self):
        self.assertEqual(REMOVED.normalised_title("ΑΠΟΦΑΣΕΙΣ  για\tεξετάσεις "),
                         REMOVED.normalised_title("αποφάσεις για εξετασεις"))

    def test_other_words_differ(self):
        self.assertNotEqual(REMOVED.normalised_title("Τιμές 2025"), REMOVED.normalised_title("Τιμές 2026"))


class OriginTest(unittest.TestCase):
    def test_migrated(self):
        self.assertEqual(REMOVED.origin_of(record("d1", "T", "A", migrated=True)), ("migrated", ""))

    def test_harvested(self):
        self.assertEqual(REMOVED.origin_of(record("d1", "T", "A", harvest="Harvester A")), ("harvested", "Harvester A"))

    def test_published_on_the_portal(self):
        self.assertEqual(REMOVED.origin_of(record("d1", "T", "A")), ("published", ""))


class ResourceFactsTest(unittest.TestCase):
    def test_counts(self):
        dataset = record("d1", "T", "A")
        dataset["resources"] = [
            {"id": "r1", "url": f"https://data.gov.gr/dataset/d1/resource/{FILE_ID}/download/a.csv", "format": "csv",
             "archiver": {"is_broken": False}},
            {"id": "r2", "url": "https://example.org/b.xlsx", "format": "XLSX", "archiver": {"is_broken": True}},
            {"id": "r3", "url": "https://example.org/page", "format": ""},
            {"id": "r4", "url": "https://data.gov.gr/zip/1", "format": "ZIP", "downloadall_datapackage_hash": "abc"},
        ]
        self.assertEqual(REMOVED.resource_facts(CHECKS, dataset),
                         {"resources": 3, "formats": "CSV; XLSX", "on_portal": 1, "linked": 2, "link_checked": 2,
                          "link_broken": 1})


class TracesTest(unittest.TestCase):
    def traces(self, first, second, identifier):
        index = REMOVED.index_records(CHECKS, first, second)
        dataset = next(item for item in first if item["id"] == identifier)
        return REMOVED.traces_of(CHECKS, dataset, index)

    def test_twin_still_on_the_portal_is_a_duplicate(self):
        first = [record("t1", "Δίδυμο", "Α"), record("t2", "ΔΙΔΥΜΟ", "Α")]
        found = self.traces(first, [record("t2", "ΔΙΔΥΜΟ", "Α")], "t1")
        self.assertEqual([item["id"] for item in found["d"]], ["t2"])

    def test_twin_removed_as_well_is_no_duplicate(self):
        first = [record("t1", "Δίδυμο", "Α"), record("t2", "ΔΙΔΥΜΟ", "Α")]
        self.assertEqual(self.traces(first, [], "t1")["d"], [])

    def test_same_title_of_another_organisation_is_no_trace(self):
        found = self.traces([record("t1", "Τιμές", "Α")], [record("n1", "Τιμές", "Β")], "t1")
        self.assertEqual((found["a"], found["d"]), ([], []))

    def test_record_of_the_first_snapshot_is_not_new(self):
        first = [record("t1", "Τιμές", "Α"), record("t2", "Τιμές", "Α")]
        found = self.traces(first, [record("t2", "Τιμές", "Α")], "t1")
        self.assertEqual((found["a"], [item["id"] for item in found["d"]]), ([], ["t2"]))

    def test_shared_addresses_are_counted_once_per_record(self):
        first = [record("t1", "Τ", "Α", urls=["https://e.org/1.csv", "https://e.org/2.csv"])]
        second = [record("k1", "Κ", "Α", urls=["https://e.org/1.csv", "https://e.org/2.csv", "https://e.org/1.csv"])]
        found = self.traces(first, second, "t1")
        self.assertEqual(([item["id"] for item in found["c_new"]], found["shared"]["k1"]), (["k1"], 2))

    def test_address_held_by_a_record_of_the_first_snapshot_is_an_overlap(self):
        first = [record("t1", "Τ", "Α", urls=["https://e.org/1.csv"]), record("k1", "Κ", "Α")]
        found = self.traces(first, [record("k1", "Κ", "Α", urls=["https://e.org/1.csv"])], "t1")
        self.assertEqual((found["c_new"], [item["id"] for item in found["c_existing"]]), ([], ["k1"]))

    def test_address_held_by_another_organisation_is_listed_apart(self):
        found = self.traces([record("t1", "Τ", "Α", urls=["https://e.org/1.csv"])],
                            [record("k1", "Κ", "Β", urls=["https://e.org/1.csv"])], "t1")
        self.assertEqual((found["c_new"], found["c_existing"], [item["id"] for item in found["c_other"]]),
                         ([], [], ["k1"]))

    def test_renamed_organisation_counts_as_its_successor(self):
        old, new = next(iter(REMOVED.SUCCESSORS.items()))
        first = [record("t1", "Απαλλοτριώσεις", old, urls=["https://e.org/1.csv"])]
        second = [record("k1", "Κ", new.upper(), urls=["https://e.org/1.csv"]),
                  record("n1", "ΑΠΑΛΛΟΤΡΙΩΣΕΙΣ", new)]
        found = self.traces(first, second, "t1")
        self.assertEqual(([item["id"] for item in found["c_new"]], [item["id"] for item in found["a"]], found["c_other"]),
                         (["k1"], ["n1"], []))


class PortalStateTest(unittest.TestCase):
    def test_active_and_public(self):
        body = {"success": True, "result": {"id": "d1", "state": "active", "private": False}}
        self.assertEqual(REMOVED.portal_state(answer(200, body)), REMOVED.ACTIVE)

    def test_record_shown_but_not_public(self):
        for result in ({"id": "d1", "state": "active", "private": True}, {"id": "d1", "state": "deleted"}):
            with self.subTest(result=result):
                self.assertEqual(REMOVED.portal_state(answer(200, {"success": True, "result": result})),
                                 REMOVED.NOT_PUBLIC)

    def test_authorisation_error(self):
        self.assertEqual(REMOVED.portal_state(answer(403, json.loads(FORBIDDEN_BODY))), REMOVED.NOT_PUBLIC)

    def test_not_found(self):
        self.assertEqual(REMOVED.portal_state(answer(404, json.loads(NOT_FOUND_BODY))), REMOVED.NOT_FOUND)

    def test_no_usable_answer(self):
        self.assertEqual(REMOVED.portal_state(answer(None, None, "timed out")), REMOVED.NO_ANSWER)
        self.assertEqual(REMOVED.portal_state(answer(500, None)), REMOVED.NO_ANSWER)

    def test_answer_that_does_not_come_from_ckan(self):
        for status in (403, 404):
            with self.subTest(status=status):
                item = answer(status, None)
                item["text"] = "<html>Forbidden</html>"
                self.assertEqual(REMOVED.portal_state(item), REMOVED.NO_ANSWER)

    def test_not_checked(self):
        self.assertEqual(REMOVED.portal_state(None), REMOVED.NOT_CHECKED)


class ReasonTest(unittest.TestCase):
    def number(self, **values):
        return REMOVED.propose_reason(facts(**values))[0]

    def test_back_on_the_portal_comes_first(self):
        self.assertEqual(self.number(portal_status=REMOVED.ACTIVE, trace_a="dataset/x"), 1)

    def test_published_again(self):
        for trace in ("trace_a", "trace_b", "trace_c_new"):
            with self.subTest(trace=trace):
                self.assertEqual(self.number(**{trace: "dataset/x", "trace_d": "dataset/y"}), 2)

    def test_duplicate(self):
        self.assertEqual(self.number(trace_d="dataset/y", origin="harvested", removed_same_organisation=5), 3)

    def test_overlap_with_a_record_of_the_first_snapshot(self):
        self.assertEqual(self.number(trace_c_existing="dataset/y", origin="harvested", removed_same_organisation=5), 3)

    def test_harvest_source(self):
        self.assertEqual(self.number(origin="harvested", harvest_source="H", removed_same_organisation=5), 4)

    def test_organisation_clears(self):
        self.assertEqual(self.number(removed_same_organisation=3), 5)
        self.assertEqual(self.number(origin="migrated", removed_same_organisation=15), 5)

    def test_single_withdrawal(self):
        self.assertEqual(self.number(removed_same_organisation=2), 6)
        self.assertEqual(self.number(trace_c_other_organisations="dataset/z"), 6)

    def test_evidence_and_conjecture(self):
        self.assertEqual([REMOVED.REASONS[number][1] for number in range(1, 7)], ["evidence"] * 3 + ["conjecture"] * 3)
        self.assertEqual(REMOVED.propose_reason(facts(trace_d="dataset/y"))[1:], ("duplicate removed", "evidence"))


class PackageShowStandIn:
    """Answers package_show on 127.0.0.1 with prepared replies, a list for every identifier used in turn; the last
    reply of a list answers every later request."""

    def __init__(self, replies: dict[str, list[tuple[int, str]]]):
        self.replies = {key: list(value) for key, value in replies.items()}
        self.requests: list[dict] = []
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                parts = urlsplit(self.path)
                query = {key: values[0] for key, values in parse_qs(parts.query).items()}
                stand_in.requests.append({"path": parts.path, "id": query.get("id"),
                                          "user_agent": self.headers.get("User-Agent")})
                queue = stand_in.replies.get(query.get("id"), [(404, NOT_FOUND_BODY)])
                status, body = queue.pop(0) if len(queue) > 1 else queue[0]
                payload = body.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc_info):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()


def without_waits(test: unittest.TestCase) -> None:
    for name, value in (("PAUSE_SECONDS", 0), ("RETRY_WAIT_SECONDS", 0)):
        test.addCleanup(setattr, REMOVED, name, getattr(REMOVED, name))
        setattr(REMOVED, name, value)


class CheckPortalTest(unittest.TestCase):
    def setUp(self):
        without_waits(self)

    def test_answers_are_kept_as_they_come(self):
        replies = {"d11": [(200, ACTIVE_BODY)], "d2": [(403, FORBIDDEN_BODY)],
                   "d1": [(503, "Service Unavailable"), (404, NOT_FOUND_BODY)]}
        with mock.patch.dict(os.environ, LOCAL_ADDRESSES), PackageShowStandIn(replies) as stand_in:
            status = REMOVED.check_portal([{"id": "d11", "name": "a"}, {"id": "d2", "name": "b"},
                                           {"id": "d1", "name": "c"}], stand_in.url + "/api/3/action/")
        answers = {item["id"]: item for item in status["answers"]}
        self.assertEqual({key: item["http_status"] for key, item in answers.items()}, {"d11": 200, "d2": 403, "d1": 404})
        self.assertEqual((answers["d1"]["attempts"], answers["d2"]["attempts"]), (2, 1))
        self.assertEqual(answers["d2"]["body"]["error"]["__type"], "Authorization Error")
        self.assertEqual([item["id"] for item in stand_in.requests], ["d11", "d2", "d1", "d1"])
        self.assertTrue(all(item["path"] == "/api/3/action/package_show" for item in stand_in.requests))
        self.assertTrue(all(item["user_agent"] == REMOVED.HEADERS["User-Agent"] for item in stand_in.requests))
        self.assertEqual(REMOVED.portal_state(answers["d11"]), REMOVED.ACTIVE)
        self.assertEqual(status["requests"], 4)

    def test_no_server(self):
        with PackageShowStandIn({}) as stand_in:
            address = stand_in.url
        with mock.patch.dict(os.environ, LOCAL_ADDRESSES):
            status = REMOVED.check_portal([{"id": "d1", "name": "a"}], address + "/api/3/action/")
        item = status["answers"][0]
        self.assertEqual((item["http_status"], item["attempts"]), (None, REMOVED.MAX_ATTEMPTS))
        self.assertTrue(item["error"])
        self.assertEqual(REMOVED.portal_state(item), REMOVED.NO_ANSWER)


def write_snapshot(path, records):
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for item in records:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


class CompleteRunTest(unittest.TestCase):
    def setUp(self):
        without_waits(self)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        base = Path(self.folder.name)
        self.raw, self.processed, self.out = base / "raw", base / "processed", base / "outputs"
        for folder in (self.raw, self.processed, self.out):
            folder.mkdir()
        for name, value in (("RAW_DIR", self.raw), ("PROCESSED_DIR", self.processed), ("OUT_DIR", self.out)):
            self.addCleanup(setattr, REMOVED, name, getattr(REMOVED, name))
            setattr(REMOVED, name, value)

        first = [
            record("d1", "Τιμές καυσίμων 2025", "Περιφέρεια Α", harvest="Harvester A", urls=["https://example.org/p.csv"]),
            record("d2", "Παλιά σελίδα", "Περιφέρεια Α", name="old-page", urls=["https://example.org/q.csv"]),
            record("d3", "Κοινό αρχείο", "Δήμος Β", urls=["https://example.org/shared.csv"]),
            record("d4", "Προϋπολογισμός", "Δήμος Β", urls=["https://example.org/b1.csv"]),
            record("d5", "ΠΡΟΫΠΟΛΟΓΙΣΜΟΣ", "Δήμος Β", urls=["https://example.org/b2.csv"]),
            record("k3", "Άλλο σύνολο", "Δήμος Β", urls=["https://example.org/k.csv"]),
            record("d6", "Συγκομιδή", "Περιφέρεια Γ", harvest="Harvester C", urls=["https://example.org/c.csv"]),
            record("d7", "Α1", "Διοίκηση Δ", migrated=True),
            record("d8", "Α2", "Διοίκηση Δ", migrated=True),
            record("d9", "Α3", "Διοίκηση Δ", migrated=True),
            record("d10", "Μόνο του", "Φορέας Ε", urls=["https://example.org/e.csv"]),
            record("d11", "Επιστροφή", "Φορέας Η"),
            record("d12", "Έγινε απόφαση", "Φορέας Θ"),
            record("dc1", "Απόφαση", "Φορέας Θ", kind="decision"),
            record("d13", "Νέα θέση", "Δήμος Β", urls=["https://example.org/n.csv"]),
            record("d14", "Απαλλοτριώσεις", OLD_NAME, urls=["https://example.org/m.csv"]),
            record("m1", "Ψηφιακό αρχείο", NEW_NAME, urls=["https://example.org/m.csv"]),
        ]
        second = [
            record("n3", "Νέο σύνολο", "Δήμος Β", urls=["https://example.org/n.csv"], created="2026-11-20T08:00:00"),
            record("m1", "Ψηφιακό αρχείο", NEW_NAME, urls=["https://example.org/m.csv"]),
            record("s1", "Νέο σύνολο του υπουργείου", NEW_NAME, created="2026-11-10T08:00:00"),
            record("n1", "ΤΙΜΕΣ ΚΑΥΣΙΜΩΝ 2025", "Περιφέρεια Α", created="2026-11-14T08:00:00"),
            record("n2", "Απόφαση διάθεσης", "Περιφέρεια Α", kind="decision", name="old-page",
                   created="2026-11-06T08:00:00"),
            record("d5", "ΠΡΟΫΠΟΛΟΓΙΣΜΟΣ", "Δήμος Β", urls=["https://example.org/b2.csv"]),
            record("k3", "Άλλο σύνολο", "Δήμος Β", urls=["https://example.org/k.csv", "https://example.org/shared.csv"]),
            record("x1", "Άλλος φορέας", "Φορέας Ζ", urls=["https://example.org/e.csv"], created="2026-11-02T08:00:00"),
            record("d12", "Έγινε απόφαση", "Φορέας Θ", kind="decision"),
            record("dc1", "Απόφαση", "Φορέας Θ", kind="decision"),
        ]
        write_snapshot(self.raw / "catalog_2026-10-24.jsonl.gz", first)
        write_snapshot(self.raw / "catalog_2026-11-25.jsonl.gz", second)
        datasets = [item for item in first if item["type"] == "dataset"]
        write_rows(self.processed / "metadata_checks_2026-10-24.csv",
                   [{"id": item["id"], **{column: "2" for column in REMOVED.SCORE_COLUMNS}} for item in datasets])
        write_rows(self.processed / "mqa_records_2026-10-24.csv",
                   [{"id": item["id"], "kind": item["type"], "final": "5.25", "band": "Excellent"} for item in first])

    def run_main(self, *extra):
        return REMOVED.main(["--first", str(self.raw / "catalog_2026-10-24.jsonl.gz"),
                             "--second", str(self.raw / "catalog_2026-11-25.jsonl.gz"), *extra])

    def write_status(self, day, answers):
        document = {"checked_utc_start": f"{day}T10:00:00+00:00", "answers": answers}
        (self.raw / f"removed_status_{day}.json").write_text(json.dumps(document), encoding="utf-8")

    def test_run_with_a_recorded_check(self):
        self.write_status("2026-12-01", [{"id": "d11", "http_status": 404, "body": json.loads(NOT_FOUND_BODY)}])
        self.write_status("2026-12-04", [
            {"id": "d11", "http_status": 200, "body": json.loads(ACTIVE_BODY)},
            {"id": "d2", "http_status": 403, "body": json.loads(FORBIDDEN_BODY)},
            {"id": "d1", "http_status": 404, "body": json.loads(NOT_FOUND_BODY)},
        ])
        self.assertEqual(self.run_main(), 0)
        rows = read_rows(self.processed / "removed_datasets_2026-11-25.csv")
        self.assertEqual(set(rows), {"d1", "d2", "d3", "d4", "d6", "d7", "d8", "d9", "d10", "d11", "d13", "d14"})
        self.assertEqual({key: row["reason_number"] for key, row in rows.items()},
                         {"d1": "2", "d2": "2", "d3": "3", "d4": "3", "d6": "4", "d7": "5", "d8": "5", "d9": "5",
                          "d10": "6", "d11": "1", "d13": "2", "d14": "3"})
        self.assertEqual((rows["d1"]["trace_a"], rows["d2"]["trace_b"], rows["d3"]["trace_c_existing"],
                          rows["d4"]["trace_d"], rows["d13"]["trace_c_new"], rows["d14"]["trace_c_existing"]),
                         ("dataset/page-n1", "decision/old-page", "dataset/page-k3", "dataset/page-d5", "dataset/page-n3",
                          "dataset/page-m1"))
        self.assertEqual((rows["d10"]["trace_c_new"], rows["d10"]["trace_c_existing"],
                          rows["d10"]["trace_c_other_organisations"]), ("", "", "dataset/page-x1"))
        self.assertEqual((rows["d1"]["new_records_for_review"], rows["d14"]["new_records_for_review"],
                          rows["d10"]["new_records_for_review"]),
                         ("dataset/page-n1; decision/old-page", "dataset/page-s1", ""))
        self.assertIn("dataset/page-k3 holds the address of 1 resource and was already on the first snapshot",
                      rows["d3"]["evidence"])
        self.assertEqual({key: rows[key]["portal_status"] for key in ("d11", "d2", "d1", "d3")},
                         {"d11": REMOVED.ACTIVE, "d2": REMOVED.NOT_PUBLIC, "d1": REMOVED.NOT_FOUND,
                          "d3": REMOVED.NOT_CHECKED})
        self.assertEqual((rows["d2"]["portal_http_status"], rows["d3"]["portal_http_status"]), ("403", ""))
        self.assertEqual((rows["d1"]["origin"], rows["d1"]["harvest_source"], rows["d7"]["origin"], rows["d4"]["origin"]),
                         ("harvested", "Harvester A", "migrated", "published"))
        self.assertEqual((rows["d1"]["removed_same_organisation"], rows["d7"]["removed_same_organisation"],
                          rows["d1"]["removed_same_source"]), ("2", "3", "1"))
        self.assertEqual((rows["d1"]["organisation_first"], rows["d1"]["organisation_second"],
                          rows["d1"]["organisation_new_records"], rows["d1"]["organisation_new_types"]),
                         ("2", "1", "2", "dataset: 1; decision: 1"))
        self.assertEqual((rows["d1"]["mqa_final"], rows["d1"]["m7_score"], rows["d1"]["address"]),
                         ("5.25", "2", "https://data.gov.gr/dataset/page-d1"))
        self.assertEqual((rows["d3"]["resources"], rows["d3"]["linked"], rows["d3"]["views_total"]), ("1", "1", "7"))
        self.assertIn("dataset/page-n1, created 2026-11-14", rows["d1"]["evidence"])
        self.assertIn("not found (404)", rows["d1"]["evidence"])
        self.assertEqual((rows["d6"]["basis"], rows["d11"]["basis"]), ("conjecture", "evidence"))
        summary = (self.out / "removed_2026-11-25" / "summary.md").read_text(encoding="utf-8")
        self.assertIn("# Datasets removed between the snapshots of 2026-10-24 and 2026-11-25", summary)
        self.assertIn("| removed: datasets of the first snapshot that the second does not hold as any record | 12 |",
                      summary)
        self.assertIn("| datasets of the first snapshot that the second holds as another type of record | 1 |", summary)
        self.assertIn("| 2. published again under a new identifier | evidence | 3 |", summary)
        self.assertIn("| 3. duplicate removed | evidence | 3 |", summary)
        self.assertIn("| 5. cleared by the organisation | conjecture | 3 |", summary)
        self.assertIn("| a. a new record with the same title and organisation | 1 |", summary)
        self.assertIn("| at least one of a to d | 6 |", summary)
        self.assertIn("removed_status_2026-12-04.json", summary)
        self.assertIn("| 403 | not public (deleted or private) | 1 |", summary)

    def test_run_without_a_check(self):
        self.assertEqual(self.run_main(), 0)
        rows = read_rows(self.processed / "removed_datasets_2026-11-25.csv")
        self.assertEqual({row["portal_status"] for row in rows.values()}, {REMOVED.NOT_CHECKED})
        self.assertEqual((rows["d11"]["reason_number"], rows["d1"]["reason_number"]), ("6", "2"))
        summary = (self.out / "removed_2026-11-25" / "summary.md").read_text(encoding="utf-8")
        self.assertIn("--check-portal", summary)

    def test_check_of_the_portal_is_recorded_and_used(self):
        replies = {"d11": [(200, ACTIVE_BODY)], "d2": [(403, FORBIDDEN_BODY)]}
        with mock.patch.dict(os.environ, LOCAL_ADDRESSES), PackageShowStandIn(replies) as stand_in:
            self.addCleanup(setattr, REMOVED, "API_URL", REMOVED.API_URL)
            REMOVED.API_URL = stand_in.url + "/api/3/action/"
            self.assertEqual(self.run_main("--check-portal"), 0)
        self.assertEqual(len(stand_in.requests), 12)
        status_files = sorted(self.raw.glob("removed_status_*.json"))
        self.assertEqual(len(status_files), 1)
        document = json.loads(status_files[0].read_text(encoding="utf-8"))
        self.assertEqual(len(document["answers"]), 12)
        rows = read_rows(self.processed / "removed_datasets_2026-11-25.csv")
        self.assertEqual((rows["d11"]["reason_number"], rows["d2"]["portal_status"], rows["d4"]["portal_status"]),
                         ("1", REMOVED.NOT_PUBLIC, REMOVED.NOT_FOUND))

    def test_second_snapshot_must_be_later(self):
        with self.assertRaises(SystemExit):
            REMOVED.main(["--first", str(self.raw / "catalog_2026-11-25.jsonl.gz"),
                          "--second", str(self.raw / "catalog_2026-10-24.jsonl.gz")])


if __name__ == "__main__":
    unittest.main()
