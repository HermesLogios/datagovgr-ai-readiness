"""Tests of scripts/verify_downloads.py: the downloaded files of the sample are compared with the SHA-256 checksums
that the download test recorded, the address of a changed file can be asked again, and nothing is changed by either.
With the option of the restore, a changed or missing file is written again only from an answer that has the recorded
checksum, and the changed file is set aside, not deleted."""
import contextlib
import csv
import hashlib
import importlib.util
import io
import os
import tempfile
import threading
import unittest
from unittest import mock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["sample_id", "dataset", "resource_id", "position", "declared_format", "address", "address_source", "outcome",
          "bytes", "sha256", "file"]


def load_script():
    spec = importlib.util.spec_from_file_location("verify_downloads_under_test", ROOT / "scripts" / "verify_downloads.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VERIFY = load_script()


def checksum(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class Tree:
    """A project folder with a table of the download test and the files that it names."""

    def __init__(self, folder: str):
        self.root = Path(folder)
        self.table = self.root / "data" / "processed" / "resource_downloads_2026-10-24.csv"
        self.rows = []

    def add(self, sample_id: str, position: int, recorded: bytes, on_disk: bytes | None, saved: bool = True,
            address: str = "") -> Path:
        """One row of the table; the file on disk holds on_disk, or is absent when on_disk is None."""
        relative = f"data/raw/resources/{sample_id}/r{position:03d}_abcdef12.csv" if saved else ""
        self.rows.append({
            "sample_id": sample_id, "dataset": "dataset-of-" + sample_id.lower(), "resource_id": f"abcdef12-{position}",
            "position": position, "declared_format": "XLS", "address": address,
            "address_source": "url" if address else "none", "outcome": "available" if saved else "failed",
            "bytes": len(recorded) if saved else 0, "sha256": checksum(recorded) if saved else "", "file": relative,
        })
        path = self.root / relative if saved else self.root
        if saved and on_disk is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(on_disk)
        return path

    def write(self) -> None:
        self.table.parent.mkdir(parents=True, exist_ok=True)
        with open(self.table, "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(self.rows)


class ComparisonWithTheRecordedChecksums(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.tree = Tree(self.folder.name)

    def states(self) -> dict:
        self.tree.write()
        return {(r["sample_id"], r["position"]): r["state"] for r in VERIFY.verify(self.tree.table, self.tree.root)}

    def test_file_with_the_recorded_content_is_the_same(self):
        self.tree.add("S01", 1, b"a,b\n1,2\n", b"a,b\n1,2\n")
        self.assertEqual(self.states(), {("S01", "r001"): "same"})

    def test_file_with_other_content_of_the_same_length_is_changed(self):
        self.tree.add("S02", 1, b"a,b\n1,2\n", b"a,b\n1,3\n")
        self.assertEqual(self.states(), {("S02", "r001"): "changed"})

    def test_file_with_another_length_is_changed(self):
        self.tree.add("S03", 2, b"a,b\n1,2\n", b"a,b\n1,2\n3,4\n")
        self.assertEqual(self.states(), {("S03", "r002"): "changed"})

    def test_absent_file_is_missing(self):
        self.tree.add("S04", 1, b"a,b\n1,2\n", None)
        self.assertEqual(self.states(), {("S04", "r001"): "missing"})

    def test_resource_without_a_saved_file_is_not_compared(self):
        self.tree.add("S05", 1, b"", None, saved=False)
        self.tree.add("S05", 2, b"x\n", b"x\n")
        self.assertEqual(self.states(), {("S05", "r002"): "same"})

    def test_result_of_a_changed_file_gives_both_sizes_and_the_checksum_on_disk(self):
        self.tree.add("S06", 1, b"12345", b"1234567")
        self.tree.write()
        result = VERIFY.verify(self.tree.table, self.tree.root)[0]
        self.assertEqual((result["recorded_bytes"], result["bytes_on_disk"]), (5, 7))
        self.assertEqual(result["sha256_on_disk"], checksum(b"1234567"))
        self.assertRegex(result["written"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")


class RunOfTheScript(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.tree = Tree(self.folder.name)

    def run_script(self) -> tuple[int, str]:
        self.tree.write()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = VERIFY.main(["--downloads", str(self.tree.table), "--root", str(self.tree.root)])
        return code, output.getvalue()

    def test_every_file_the_same_ends_with_code_zero(self):
        self.tree.add("S01", 1, b"one", b"one")
        self.tree.add("S01", 2, b"two", b"two")
        code, text = self.run_script()
        self.assertEqual(code, 0)
        self.assertIn("Files with a recorded checksum: 2", text)
        self.assertIn("same as downloaded: 2", text)
        self.assertIn("changed: 0", text)
        self.assertIn("missing: 0", text)

    def test_changed_and_missing_files_are_listed_and_end_with_code_one(self):
        self.tree.add("S01", 1, b"one", b"one")
        self.tree.add("S26", 1, b"12345", b"1234567")
        self.tree.add("S30", 3, b"abc", None)
        code, text = self.run_script()
        self.assertEqual(code, 1)
        self.assertIn("same as downloaded: 1", text)
        self.assertIn("changed: 1", text)
        self.assertIn("missing: 1", text)
        changed = next(line for line in text.splitlines() if line.lstrip().startswith("S26 r001"))
        self.assertIn("data/raw/resources/S26/r001_abcdef12.csv", changed)
        self.assertIn("5 bytes recorded, 7 on disk", changed)
        self.assertIn(checksum(b"1234567"), changed)
        missing = next(line for line in text.splitlines() if line.lstrip().startswith("S30 r003"))
        self.assertIn("missing", missing)

    def test_the_run_changes_no_file(self):
        changed = self.tree.add("S26", 1, b"12345", b"1234567")
        same = self.tree.add("S01", 1, b"one", b"one")
        self.tree.write()
        before = {path: (path.read_bytes(), os.stat(path).st_mtime_ns) for path in (changed, same, self.tree.table)}
        with contextlib.redirect_stdout(io.StringIO()):
            VERIFY.main(["--downloads", str(self.tree.table), "--root", str(self.tree.root)])
        after = {path: (path.read_bytes(), os.stat(path).st_mtime_ns) for path in (changed, same, self.tree.table)}
        self.assertEqual(before, after)
        self.assertEqual(sorted(p.name for p in self.tree.table.parent.iterdir()), [self.tree.table.name])

    def test_paths_are_printed_from_the_project_folder(self):
        self.tree.add("S26", 1, b"12345", b"1234567")
        code, text = self.run_script()
        self.assertIn("Table of the download test: " + str(Path("data") / "processed" / self.tree.table.name), text)
        self.assertNotIn(str(self.tree.root.resolve()), text)

    def test_missing_table_ends_with_code_two(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = VERIFY.main(["--downloads", str(self.tree.table), "--root", str(self.tree.root)])
        self.assertEqual(code, 2)
        self.assertIn("not found", output.getvalue())

    def test_newest_table_is_read_when_none_is_given(self):
        self.tree.add("S01", 1, b"one", b"one")
        self.tree.write()
        older = self.tree.table.with_name("resource_downloads_2026-09-01.csv")
        older.write_text(",".join(FIELDS) + "\n", encoding="utf-8-sig")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = VERIFY.main(["--root", str(self.tree.root)])
        self.assertEqual(code, 0)
        self.assertIn("resource_downloads_2026-10-24.csv", output.getvalue())
        self.assertIn("Files with a recorded checksum: 1", output.getvalue())


class Publisher:
    """A local web server that answers every request of a path with the next of the prepared files."""

    def __init__(self, files: list[bytes]):
        self.files = list(files)
        self.requests: list[dict] = []
        publisher = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                publisher.requests.append({"path": self.path, "user_agent": self.headers.get("User-Agent")})
                body = publisher.files[min(len(publisher.requests), len(publisher.files)) - 1]
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.ms-excel")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc_info):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()


RECORDED = b"0123456789" * 10
ON_DISK = b"0123456789" * 4 + b"01234xx789" + b"0123456789" * 4 + b"012345678y"
ANOTHER = b"z" + RECORDED[1:]
LONGER = RECORDED + b"more"


class AnswersOfTheAddressAskedAgain(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.tree = Tree(self.folder.name)
        self.pause = VERIFY.PAUSE_SECONDS
        VERIFY.PAUSE_SECONDS = 0
        self.addCleanup(setattr, VERIFY, "PAUSE_SECONDS", self.pause)

    def run_script(self, *options: str) -> tuple[int, list[str]]:
        self.tree.write()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = VERIFY.main(["--downloads", str(self.tree.table), "--root", str(self.tree.root), *options])
        return code, output.getvalue().splitlines()

    def answers(self, lines: list[str]) -> list[str]:
        return [line.strip() for line in lines if ": answer " in line]

    def test_each_answer_is_compared_with_the_record_and_with_the_file_on_disk(self):
        with Publisher([RECORDED, ON_DISK, ANOTHER]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            code, lines = self.run_script("--again", "3")
        answers = self.answers(lines)
        self.assertEqual(len(answers), 3)
        self.assertTrue(answers[0].startswith("S26 r001: answer 1: HTTP 200, 100 bytes, SHA-256 " + checksum(RECORDED)))
        self.assertIn("the recorded checksum", answers[0])
        self.assertIn("differs from the file on disk in 3 bytes, between positions 45 and 99", answers[0])
        self.assertIn("the checksum of the file on disk", answers[1])
        self.assertNotIn("differs", answers[1])
        self.assertIn("another checksum", answers[2])
        self.assertIn("differs from the file on disk in 4 bytes, between positions 0 and 99", answers[2])
        self.assertEqual(code, 1)

    def test_differing_bytes_are_counted_across_the_pieces_in_which_the_contents_are_read(self):
        piece = VERIFY.CHUNK_BYTES
        VERIFY.CHUNK_BYTES = 16
        self.addCleanup(setattr, VERIFY, "CHUNK_BYTES", piece)
        self.assertEqual(VERIFY.differing_bytes(RECORDED, ON_DISK), (3, 45, 99))
        self.assertEqual(VERIFY.differing_bytes(RECORDED, RECORDED), (0, -1, -1))
        self.assertIsNone(VERIFY.differing_bytes(RECORDED, LONGER))

    def test_answer_of_another_size_is_reported_without_positions(self):
        with Publisher([LONGER]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            code, lines = self.run_script("--again", "1")
        answer = self.answers(lines)[0]
        self.assertIn("HTTP 200, 104 bytes", answer)
        self.assertIn("another checksum", answer)
        self.assertIn("another size than the file on disk", answer)

    def test_the_request_is_that_of_the_download_test(self):
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls#sheet")
            self.run_script("--again", "2")
        self.assertEqual([request["path"] for request in publisher.requests], ["/files/bulletin.xls"] * 2)
        self.assertEqual({request["user_agent"] for request in publisher.requests},
                         {"datagovgr-ai-readiness/0.1 (research project; GFOSS internship)"})

    def test_the_address_is_built_as_in_the_download_test(self):
        script = VERIFY.download_script()
        file = {"address": "http://example.org/files/bulletin.xls#sheet", "declared_format": "XLS"}
        service = {"address": "http://example.org/wms?layers=parcels", "declared_format": "WMS"}
        self.assertEqual(VERIFY.request_address(file, script), "http://example.org/files/bulletin.xls")
        self.assertEqual(VERIFY.request_address(service, script),
                         "http://example.org/wms?layers=parcels&service=WMS&request=GetCapabilities")

    def test_no_request_without_the_option_and_none_for_files_that_are_the_same(self):
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            self.run_script()
            self.assertEqual(publisher.requests, [])
        self.tree.rows.clear()
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S01", 1, RECORDED, RECORDED, address=publisher.url + "/files/table.xls")
            code, lines = self.run_script("--again", "2")
            self.assertEqual(publisher.requests, [])
        self.assertEqual(code, 0)
        self.assertEqual(self.answers(lines), [])

    def test_missing_file_is_asked_again_and_compared_with_the_record(self):
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S30", 2, RECORDED, None, address=publisher.url + "/files/map.xls")
            code, lines = self.run_script("--again", "1")
        answer = self.answers(lines)[0]
        self.assertTrue(answer.startswith("S30 r002: answer 1: HTTP 200, 100 bytes"))
        self.assertIn("the recorded checksum", answer)
        self.assertNotIn("file on disk", answer)

    def test_address_that_does_not_answer_is_reported(self):
        with Publisher([RECORDED]) as publisher:
            closed = publisher.url
        self.tree.add("S26", 1, RECORDED, ON_DISK, address=closed + "/files/bulletin.xls")
        code, lines = self.run_script("--again", "1")
        self.assertIn("no answer", self.answers(lines)[0])
        self.assertEqual(code, 1)

    def test_the_requests_save_and_change_nothing(self):
        with Publisher([RECORDED, ANOTHER]) as publisher:
            changed = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            self.tree.write()
            listing = sorted(str(path) for path in self.tree.root.rglob("*"))
            before = (changed.read_bytes(), os.stat(changed).st_mtime_ns, self.tree.table.read_bytes())
            self.run_script("--again", "2")
        self.assertEqual(before, (changed.read_bytes(), os.stat(changed).st_mtime_ns, self.tree.table.read_bytes()))
        self.assertEqual(listing, sorted(str(path) for path in self.tree.root.rglob("*")))


class RestoreOfTheChangedFiles(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.tree = Tree(self.folder.name)
        self.set_aside = self.tree.root / "review" / "changed_downloads"

    def run_script(self, *options: str) -> tuple[int, list[str]]:
        self.tree.write()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = VERIFY.main(["--downloads", str(self.tree.table), "--root", str(self.tree.root), *options])
        return code, output.getvalue().splitlines()

    def line_of(self, lines: list[str], start: str) -> str:
        return next(line.strip() for line in lines if line.strip().startswith(start))

    def test_changed_file_is_replaced_by_the_answer_with_the_recorded_checksum(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            self.tree.write()
            table = self.tree.table.read_bytes()
            code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), RECORDED)
        self.assertEqual((self.set_aside / "S26" / path.name).read_bytes(), ON_DISK)
        self.assertEqual(self.tree.table.read_bytes(), table)
        self.assertEqual(len(publisher.requests), 1)
        self.assertEqual(code, 0)
        line = self.line_of(lines, "S26 r001: restored")
        self.assertIn("the answer has the recorded checksum (HTTP 200, 100 bytes)", line)
        self.assertIn("the changed file was moved to " + str(Path("review") / "changed_downloads" / "S26" / path.name),
                      line)
        after = lines[lines.index("After the restore:"):]
        self.assertEqual(after[1:5], ["Files with a recorded checksum: 1", "  same as downloaded: 1", "  changed: 0",
                                      "  missing: 0"])

    def test_the_file_set_aside_keeps_the_date_of_the_changed_file(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            os.utime(path, (1_762_275_731, 1_762_275_731))
            self.run_script("--restore")
        self.assertEqual(int(os.stat(self.set_aside / "S26" / path.name).st_mtime), 1_762_275_731)

    def test_the_line_of_a_restored_file_gives_the_positions_in_which_the_changed_file_differs(self):
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            code, lines = self.run_script("--restore")
        self.assertIn("it differs from the restored file in 3 bytes: positions 45 to 46; 99",
                      self.line_of(lines, "S26 r001: restored"))

    def test_changed_file_of_another_size_is_restored_without_positions(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, LONGER, address=publisher.url + "/files/bulletin.xls")
            code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), RECORDED)
        self.assertIn("it has another size than the restored file (104 bytes)", self.line_of(lines, "S26 r001: restored"))

    def test_answer_with_another_checksum_restores_nothing(self):
        with Publisher([ANOTHER]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            before = (path.read_bytes(), os.stat(path).st_mtime_ns)
            code, lines = self.run_script("--restore")
        self.assertEqual((path.read_bytes(), os.stat(path).st_mtime_ns), before)
        self.assertFalse(self.set_aside.exists())
        self.assertEqual(sorted(item.name for item in path.parent.iterdir()), [path.name])
        self.assertEqual(code, 1)
        line = self.line_of(lines, "S26 r001: not restored")
        self.assertIn("the answer has another checksum (HTTP 200, 100 bytes, SHA-256 " + checksum(ANOTHER) + ")", line)
        self.assertIn("nothing was changed", line)

    def test_missing_file_is_written_from_the_answer_with_the_recorded_checksum(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S30", 2, RECORDED, None, address=publisher.url + "/files/map.xls")
            code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), RECORDED)
        self.assertFalse(self.set_aside.exists())
        self.assertEqual(code, 0)
        line = self.line_of(lines, "S30 r002: restored")
        self.assertNotIn("moved", line)

    def test_an_earlier_file_set_aside_is_not_replaced(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            earlier = self.set_aside / "S26" / path.name
            earlier.parent.mkdir(parents=True)
            earlier.write_bytes(b"earlier")
            code, lines = self.run_script("--restore")
        second = earlier.with_name("r001_abcdef12_2.csv")
        self.assertEqual(earlier.read_bytes(), b"earlier")
        self.assertEqual(second.read_bytes(), ON_DISK)
        self.assertIn(str(Path("review") / "changed_downloads" / "S26" / second.name),
                      self.line_of(lines, "S26 r001: restored"))

    def test_no_temporary_file_remains_and_the_next_run_finds_every_file_the_same(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            self.run_script("--restore")
            code, lines = self.run_script()
        self.assertEqual(sorted(item.name for item in path.parent.iterdir()), [path.name])
        self.assertEqual(code, 0)
        self.assertIn("  same as downloaded: 1", lines)

    def test_files_that_are_the_same_are_not_asked_and_not_touched(self):
        with Publisher([ANOTHER]) as publisher:
            path = self.tree.add("S01", 1, RECORDED, RECORDED, address=publisher.url + "/files/table.xls")
            before = (path.read_bytes(), os.stat(path).st_mtime_ns)
            code, lines = self.run_script("--restore")
        self.assertEqual(publisher.requests, [])
        self.assertEqual((path.read_bytes(), os.stat(path).st_mtime_ns), before)
        self.assertFalse(self.set_aside.exists())
        self.assertEqual(code, 0)
        self.assertEqual([line for line in lines if "restore" in line.lower()], [])

    def test_only_the_changed_file_is_asked_when_other_files_are_the_same(self):
        with Publisher([RECORDED]) as publisher:
            same = self.tree.add("S01", 1, RECORDED, RECORDED, address=publisher.url + "/files/table.xls")
            changed = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            before = os.stat(same).st_mtime_ns
            code, lines = self.run_script("--restore")
        self.assertEqual([request["path"] for request in publisher.requests], ["/files/bulletin.xls"])
        self.assertEqual(os.stat(same).st_mtime_ns, before)
        self.assertEqual(sorted(item.name for item in self.set_aside.iterdir()), ["S26"])
        self.assertEqual(changed.read_bytes(), RECORDED)
        self.assertEqual(code, 0)

    def test_address_that_does_not_answer_restores_nothing(self):
        with Publisher([RECORDED]) as publisher:
            closed = publisher.url
        path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=closed + "/files/bulletin.xls")
        code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), ON_DISK)
        self.assertFalse(self.set_aside.exists())
        self.assertEqual(code, 1)
        self.assertIn("no answer", self.line_of(lines, "S26 r001: not restored"))

    def test_file_without_an_address_is_not_restored(self):
        path = self.tree.add("S26", 1, RECORDED, ON_DISK)
        code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), ON_DISK)
        self.assertEqual(code, 1)
        self.assertIn("no address in the table", self.line_of(lines, "S26 r001: not restored"))

    def test_file_that_cannot_be_moved_is_left_as_it_is(self):
        with Publisher([RECORDED]) as publisher:
            path = self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls")
            with mock.patch.object(Path, "replace", side_effect=PermissionError("the file is in use")):
                code, lines = self.run_script("--restore")
        self.assertEqual(path.read_bytes(), ON_DISK)
        self.assertEqual(sorted(item.name for item in path.parent.iterdir()), [path.name])
        self.assertEqual(code, 1)
        self.assertIn("the file could not be moved or written (PermissionError)",
                      self.line_of(lines, "S26 r001: not restored"))

    def test_the_request_of_the_restore_is_that_of_the_download_test(self):
        with Publisher([RECORDED]) as publisher:
            self.tree.add("S26", 1, RECORDED, ON_DISK, address=publisher.url + "/files/bulletin.xls#sheet")
            self.run_script("--restore")
        self.assertEqual([request["path"] for request in publisher.requests], ["/files/bulletin.xls"])
        self.assertEqual(publisher.requests[0]["user_agent"],
                         "datagovgr-ai-readiness/0.1 (research project; GFOSS internship)")


class GroupsOfDifferingPositions(unittest.TestCase):
    def test_consecutive_positions_make_one_group(self):
        self.assertEqual(VERIFY.differing_groups(RECORDED, ON_DISK), [(45, 46), (99, 99)])
        self.assertEqual(VERIFY.differing_groups(RECORDED, RECORDED), [])
        self.assertIsNone(VERIFY.differing_groups(RECORDED, LONGER))

    def test_a_group_continues_across_the_pieces_in_which_the_contents_are_read(self):
        piece = VERIFY.CHUNK_BYTES
        VERIFY.CHUNK_BYTES = 16
        self.addCleanup(setattr, VERIFY, "CHUNK_BYTES", piece)
        other = bytearray(RECORDED)
        for position in (14, 15, 16, 17, 40):
            other[position] = ord("x")
        self.assertEqual(VERIFY.differing_groups(RECORDED, bytes(other)), [(14, 17), (40, 40)])

    def test_positions_are_written_as_groups_and_a_long_list_is_cut(self):
        self.assertEqual(VERIFY.positions_text([(551, 565), (48236, 48243)]), "positions 551 to 565; 48,236 to 48,243")
        self.assertEqual(VERIFY.positions_text([(7, 7)]), "position 7")
        many = [(index * 10, index * 10) for index in range(VERIFY.GROUPS_LISTED + 3)]
        text = VERIFY.positions_text(many)
        self.assertTrue(text.startswith("positions 0; 10; 20"))
        self.assertTrue(text.endswith("; and 3 more groups"))
        self.assertEqual(text.count(";"), VERIFY.GROUPS_LISTED)


if __name__ == "__main__":
    unittest.main()
