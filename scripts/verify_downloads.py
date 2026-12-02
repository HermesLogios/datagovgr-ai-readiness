r"""
verify_downloads.py
Comparison of the downloaded files of the sample with the checksums of the download test.

What it does:
  1. Reads the table of the download test (data/processed/resource_downloads_YYYY-MM-DD.csv,
     the newest one or the one given with --downloads). For every resource whose file was
     saved, it computes the SHA-256 checksum of the file in data/raw/resources and compares it
     with the checksum that 05_resource_download.py recorded when the file arrived. It prints
     how many files are the same, how many were changed and how many are missing, and one line
     for every changed or missing file: sample id, position, path, size recorded and size on
     disk, time of the last change of the file on disk, checksum on disk.
  2. With --again N, the address of every changed or missing file is asked again N times, with
     the request of the download test, and every answer is compared with the recorded checksum
     and with the file on disk: size, checksum, and the number of the bytes that differ from the
     file on disk with the positions of the first and of the last of them (position 0 is the
     first byte of the file). The answers are not saved.
  3. With --restore, the address of every changed or missing file is asked once more, with the
     request of the download test. An answer that has the recorded checksum is written in the
     place of the file. A changed file is not deleted: it is moved, with its dates, to
     review/changed_downloads/<sample id>/, and the line of the report gives the number of the
     bytes in which it differs from the restored file and their positions. An answer with
     another checksum changes nothing. The comparison of point 1 is then made again and printed.

Notes:
  - The script has no number because it is not a step of the analysis: it is run whenever the
    files of data/raw/resources must be shown to be those of the download test, for example
    before the scripts that read them are run again.
  - Without --restore nothing is written or changed: the table and the files are only read.
    The table is never changed.
  - The date of a file does not show whether the file was changed: a program can write in a
    file that it opens and leave the date as it was. Excel does so with the files of the old
    Excel format (XLS), in which it writes the name of its user when it opens them (Microsoft
    Knowledge Base, article 826741). The comparison therefore rests on the checksum alone.
  - The folder review is ignored by git (.gitignore): a file moved there holds data of its
    publisher and stays out of the repository, as the files of data/raw/resources do.
  - The second answer kept for an address of a map service (files named ..._as_is) has no
    recorded checksum and is not compared.
  - Exit code: 0 when every file is the same (after the restore, when one was asked for), 1 when
    a file was changed or is missing, 2 when the table of the download test is not found.

Usage (from the project root, with the .venv activated):
    python scripts\verify_downloads.py
    python scripts\verify_downloads.py --downloads data\processed\resource_downloads_2026-10-24.csv
    python scripts\verify_downloads.py --again 5
    python scripts\verify_downloads.py --restore

Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import importlib.util
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOWNLOAD_SCRIPT = Path(__file__).resolve().parent / "05_resource_download.py"
TABLES = "resource_downloads_*.csv"
SET_ASIDE = Path("review") / "changed_downloads"   # where a changed file is moved by the restore
CHUNK_BYTES = 1 << 20
PAUSE_SECONDS = 1.0              # pause between two requests to the same address
GROUPS_LISTED = 8                # groups of differing positions written in a line of the report


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative(path: Path, root: Path) -> str:
    """The path as written from the project folder, when it lies inside it."""
    try:
        return str(path.resolve().relative_to(root))
    except ValueError:
        return str(path)


def newest_table(root: Path) -> Path | None:
    """The table of the download test with the latest date in its name."""
    tables = sorted((root / "data" / "processed").glob(TABLES))
    return tables[-1] if tables else None


def examine(row: dict, root: Path) -> dict:
    """One saved file against its row of the table: same, changed or missing."""
    path = root / row["file"]
    result = {
        "sample_id": row["sample_id"], "position": f"r{int(row['position']):03d}", "file": row["file"],
        "address": (row.get("address") or "").strip(), "declared_format": (row.get("declared_format") or "").strip(),
        "recorded_bytes": int(row.get("bytes") or 0), "recorded_sha256": row["sha256"].strip().lower(),
        "bytes_on_disk": None, "sha256_on_disk": "", "written": "",
    }
    if not path.is_file():
        result["state"] = "missing"
        return result
    facts = path.stat()
    result["bytes_on_disk"] = facts.st_size
    result["written"] = dt.datetime.fromtimestamp(facts.st_mtime).strftime("%Y-%m-%d %H:%M")
    result["sha256_on_disk"] = sha256_of(path)
    result["state"] = "same" if result["sha256_on_disk"] == result["recorded_sha256"] else "changed"
    return result


def verify(table: Path, root: Path) -> list[dict]:
    """The result for every resource of the table with a saved file and a recorded checksum."""
    with open(table, encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if (row.get("file") or "").strip() and (row.get("sha256") or "").strip()]
    return [examine(row, root) for row in rows]


def report(results: list[dict]) -> list[str]:
    """The lines of the report: the counts and one line for every file that is not the same."""
    count = {state: sum(1 for result in results if result["state"] == state) for state in ("same", "changed", "missing")}
    lines = [
        f"Files with a recorded checksum: {len(results):,}",
        f"  same as downloaded: {count['same']:,}",
        f"  changed: {count['changed']:,}",
        f"  missing: {count['missing']:,}",
    ]
    others = [result for result in results if result["state"] != "same"]
    if others:
        lines.append("Changed or missing files:")
    for result in others:
        start = f"  {result['sample_id']} {result['position']} {result['file']}: "
        if result["state"] == "missing":
            lines.append(start + f"missing; {result['recorded_bytes']:,} bytes recorded")
        else:
            lines.append(start + f"changed; {result['recorded_bytes']:,} bytes recorded, {result['bytes_on_disk']:,} on disk; "
                                 f"last change {result['written']}; SHA-256 on disk {result['sha256_on_disk']}")
    return lines


# ---------------------------------------------------------------------------
# Differences between two contents
# ---------------------------------------------------------------------------

def differing_groups(first: bytes, second: bytes) -> list[tuple[int, int]] | None:
    """The groups of consecutive positions in which two contents of the same size differ, each as the positions of
    its first and of its last byte; None when the sizes differ."""
    if len(first) != len(second):
        return None
    groups: list[list[int]] = []
    for offset in range(0, len(first), CHUNK_BYTES):
        one, other = first[offset:offset + CHUNK_BYTES], second[offset:offset + CHUNK_BYTES]
        if one == other:
            continue
        for index, (left, right) in enumerate(zip(one, other)):
            if left == right:
                continue
            position = offset + index
            if groups and groups[-1][1] == position - 1:
                groups[-1][1] = position
            else:
                groups.append([position, position])
    return [(start, end) for start, end in groups]


def differing_bytes(first: bytes, second: bytes) -> tuple[int, int, int] | None:
    """How many bytes differ between two contents of the same size, and the positions of the first and of the last
    of them; None when the sizes differ."""
    groups = differing_groups(first, second)
    if groups is None:
        return None
    if not groups:
        return 0, -1, -1
    return sum(end - start + 1 for start, end in groups), groups[0][0], groups[-1][1]


def positions_text(groups: list[tuple[int, int]]) -> str:
    """The groups of positions as words: "positions 551 to 565; 48,236 to 48,243"."""
    listed = [f"{start:,}" if start == end else f"{start:,} to {end:,}" for start, end in groups[:GROUPS_LISTED]]
    single = len(groups) == 1 and groups[0][0] == groups[0][1]
    text = ("position " if single else "positions ") + "; ".join(listed)
    if len(groups) > GROUPS_LISTED:
        text += f"; and {len(groups) - GROUPS_LISTED:,} more groups"
    return text


# ---------------------------------------------------------------------------
# Asking an address again
# ---------------------------------------------------------------------------

def download_script():
    """05_resource_download.py as a module, so that the address and the request are those of the download test."""
    spec = importlib.util.spec_from_file_location("resource_download", DOWNLOAD_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def request_address(result: dict, script) -> str:
    """The address that the download test asked for the resource."""
    url = script.without_fragment(result["address"])
    if script.service_endpoint(url, result["declared_format"]):
        url = script.capabilities_url(url, result["declared_format"])
    return url


def describe(content: bytes, status: int, result: dict, on_disk: bytes | None) -> str:
    """One answer of an address against the recorded checksum and the file on disk."""
    checksum = hashlib.sha256(content).hexdigest()
    if checksum == result["recorded_sha256"]:
        verdict = "the recorded checksum"
    elif on_disk is not None and checksum == result["sha256_on_disk"]:
        verdict = "the checksum of the file on disk"
    else:
        verdict = "another checksum"
    text = f"HTTP {status}, {len(content):,} bytes, SHA-256 {checksum}: {verdict}"
    if on_disk is not None and checksum != result["sha256_on_disk"]:
        difference = differing_bytes(content, on_disk)
        if difference is None:
            text += "; another size than the file on disk"
        else:
            text += (f"; differs from the file on disk in {difference[0]:,} bytes, between positions {difference[1]:,} "
                     f"and {difference[2]:,}")
    return text


def ask_again(results: list[dict], times: int, root: Path) -> list[str]:
    """The lines about the answers that the addresses of the changed or missing files give now."""
    others = [result for result in results if result["state"] != "same"]
    if not others or times < 1:
        return []
    script = download_script()
    requests = script.requests
    lines = [f"Addresses of the changed or missing files, asked again on {dt.date.today().isoformat()} "
             "(the answers are not saved):"]
    with requests.Session() as session:
        for result in others:
            label = f"  {result['sample_id']} {result['position']}: "
            if not result["address"]:
                lines.append(label + "no address in the table")
                continue
            on_disk = (root / result["file"]).read_bytes() if result["state"] == "changed" else None
            url = request_address(result, script)
            for number in range(1, times + 1):
                if number > 1:
                    time.sleep(PAUSE_SECONDS)
                try:
                    answer = session.get(url, headers=script.HEADERS, timeout=script.TIMEOUT_SECONDS, allow_redirects=True)
                    lines.append(label + f"answer {number}: " + describe(answer.content, answer.status_code, result, on_disk))
                except requests.exceptions.RequestException as error:
                    lines.append(label + f"answer {number}: no answer ({type(error).__name__})")
    return lines


# ---------------------------------------------------------------------------
# Restore of the changed or missing files
# ---------------------------------------------------------------------------

def free_name(path: Path) -> Path:
    """The path itself, or the path with _2, _3 and so on before its suffix while a file with that name exists."""
    number, candidate = 1, path
    while candidate.exists():
        number += 1
        candidate = path.with_name(f"{path.stem}_{number}{path.suffix}")
    return candidate


def put_back(path: Path, content: bytes, sample_id: str, root: Path) -> str:
    """Writes the content in the place of a changed or missing file and returns the end of the line of the report. A
    changed file is moved, with its dates, to the folder of the files set aside, under a name that no file there has."""
    part = path.with_name(path.name + ".part")
    path.parent.mkdir(parents=True, exist_ok=True)
    part.write_bytes(content)
    note = ""
    try:
        if path.is_file():
            earlier = path.read_bytes()
            kept = free_name(root / SET_ASIDE / sample_id / path.name)
            kept.parent.mkdir(parents=True, exist_ok=True)
            path.replace(kept)
            groups = differing_groups(earlier, content)
            if groups is None:
                how = f"it has another size than the restored file ({len(earlier):,} bytes)"
            else:
                how = (f"it differs from the restored file in {sum(end - start + 1 for start, end in groups):,} bytes: "
                       f"{positions_text(groups)}")
            note = f"; the changed file was moved to {relative(kept, root)}; {how}"
        part.replace(path)
    finally:
        if part.exists():
            part.unlink()
    return note


def restore(results: list[dict], root: Path) -> list[str]:
    """The lines about the restore: every changed or missing file is written again from an answer of its address that
    has the recorded checksum; any other answer changes nothing."""
    others = [result for result in results if result["state"] != "same"]
    if not others:
        return []
    script = download_script()
    requests = script.requests
    lines = [f"Restore of the changed or missing files on {dt.date.today().isoformat()}:"]
    with requests.Session() as session:
        for result in others:
            label = f"  {result['sample_id']} {result['position']}: "
            if not result["address"]:
                lines.append(label + "not restored; no address in the table")
                continue
            try:
                answer = session.get(request_address(result, script), headers=script.HEADERS,
                                     timeout=script.TIMEOUT_SECONDS, allow_redirects=True)
            except requests.exceptions.RequestException as error:
                lines.append(label + f"not restored; no answer ({type(error).__name__}); nothing was changed")
                continue
            content = answer.content
            received = f"HTTP {answer.status_code}, {len(content):,} bytes"
            checksum = hashlib.sha256(content).hexdigest()
            if checksum != result["recorded_sha256"]:
                lines.append(label + f"not restored; the answer has another checksum ({received}, SHA-256 {checksum}); "
                                     "nothing was changed")
                continue
            try:
                note = put_back(root / result["file"], content, result["sample_id"], root)
            except OSError as error:
                lines.append(label + f"not restored; the file could not be moved or written ({type(error).__name__})")
                continue
            lines.append(label + f"restored; the answer has the recorded checksum ({received})" + note)
    return lines


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Comparison of the downloaded files of the sample with the checksums of "
                                                 "the download test.")
    parser.add_argument("--downloads", type=Path, default=None,
                        help="table of the download test (default: the newest in data/processed)")
    parser.add_argument("--root", type=Path, default=ROOT, help="project folder (default: the folder of this repository)")
    parser.add_argument("--again", type=int, default=0, metavar="N",
                        help="ask the address of every changed or missing file again N times and compare the answers")
    parser.add_argument("--restore", action="store_true",
                        help="write every changed or missing file again from an answer of its address that has the "
                             "recorded checksum; a changed file is moved to review/changed_downloads")
    options = parser.parse_args(arguments)
    root = options.root.resolve()
    table = options.downloads or newest_table(root)
    if table is None or not table.is_file():
        print(f"Table of the download test not found: {relative(table or root / 'data' / 'processed' / TABLES, root)}")
        return 2
    print(f"Table of the download test: {relative(table, root)}")
    results = verify(table, root)
    for line in report(results):
        print(line)
    for line in ask_again(results, options.again, root):
        print(line, flush=True)
    if options.restore and any(result["state"] != "same" for result in results):
        for line in restore(results, root):
            print(line, flush=True)
        results = verify(table, root)
        print("After the restore:")
        for line in report(results):
            print(line)
    return 0 if all(result["state"] == "same" for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
