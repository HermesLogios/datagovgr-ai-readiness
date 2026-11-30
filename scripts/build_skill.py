r"""
build_skill.py
Builds the skill mqa-check of the plugin datagovgr-quality from the sources of the repository, so that the skill holds
the same engine and the same reference lists as the scores of the study:
  - plugins/datagovgr-quality/skills/mqa-check/scripts/mqa.py, a copy of aiready/mqa.py;
  - plugins/datagovgr-quality/skills/mqa-check/references/: copies of the reference lists of data/reference, of
    criteria/mqa_format_mapping.csv and of the card criteria/mqa_mapping.md (as mapping.md), and the table of the
    indicators with their names in English and Greek (indicators.md), written from aiready/mqa.py;
  - deliverables/skill/mqa-check.zip, the skill folder as one archive for upload: the files are stored without
    compression, in a fixed order, with fixed dates and attributes and with line ends of one kind, so that the same
    files give the same archive on every system. An archive that already holds the files of the skill folder is left
    as it is.

Usage (from the project root, with the .venv activated), whenever aiready/mqa.py, a reference list, the card or a file
of the skill changes:
    python scripts\build_skill.py
    python scripts\build_skill.py --check      (reports what is out of date and changes nothing; it also prints the
                                                SHA-256 of the archive and whether a new build gives the same bytes)

Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aiready import mqa  # noqa: E402

SKILL_NAME = "mqa-check"
SKILL_DIR = ROOT / "plugins" / "datagovgr-quality" / "skills" / SKILL_NAME
ARCHIVE = ROOT / "deliverables" / "skill" / f"{SKILL_NAME}.zip"
COPIES = {
    "scripts/mqa.py": ROOT / "aiready" / "mqa.py",
    "references/mapping.md": ROOT / "criteria" / "mqa_mapping.md",
    "references/mqa_format_mapping.csv": ROOT / "criteria" / "mqa_format_mapping.csv",
    **{f"references/{name}": ROOT / "data" / "reference" / name for name in mqa.REFERENCE_FILES.values()},
}
FIXED_DATE = (1980, 1, 1, 0, 0, 0)
UNIX = 3   # system written in the archive, whatever system builds it

GREEK = {
    "dataset": {
        "title": "Τίτλος", "description": "Περιγραφή", "keyword": "Λέξεις-κλειδιά", "theme": "Κατηγορίες (θέμα)",
        "spatial": "Χωρική κάλυψη", "temporal": "Χρονική κάλυψη", "modified": "Ημερομηνία τροποποίησης",
        "issued": "Ημερομηνία έκδοσης", "relation": "Σχετικός πόρος", "legislation": "Εφαρμοστέα νομοθεσία",
        "identifier": "Αναγνωριστικό", "landing_page": "Σελίδα του συνόλου", "adms_identifier": "Αναγνωριστικό (ADMS)",
        "publisher": "Εκδότης", "contact_point": "Σημείο επικοινωνίας",
        "access_rights_vocabulary": "Λεξιλόγιο δικαιωμάτων πρόσβασης", "access_rights": "Δικαιώματα πρόσβασης",
        "provenance": "Προέλευση",
    },
    "distribution": {
        "description": "Περιγραφή", "title": "Τίτλος", "issued": "Ημερομηνία έκδοσης",
        "modified": "Ημερομηνία τροποποίησης", "access_url": "Διεύθυνση πρόσβασης", "format": "Μορφή",
        "access_url_test": "Έλεγχος διεύθυνσης πρόσβασης", "download_url": "Διεύθυνση λήψης",
        "download_url_test": "Έλεγχος διεύθυνσης λήψης", "media_type": "Τύπος μέσου (media type)",
        "byte_size": "Μέγεθος αρχείου", "format_vocabulary": "Μορφή από λεξιλόγιο",
        "non_proprietary": "Μη ιδιόκτητη μορφή", "machine_readable": "Μηχαναγνώσιμη μορφή",
        "media_type_vocabulary": "Τύπος μέσου από λεξιλόγιο", "license": "Άδεια",
        "license_vocabulary": "Άδεια από λεξιλόγιο", "rights": "Δικαιώματα", "documentation": "Τεκμηρίωση",
        "status": "Κατάσταση",
    },
    "data service": {
        "title": "Τίτλος", "keyword": "Λέξεις-κλειδιά", "theme": "Κατηγορίες (θέμα)",
        "endpoint_url": "Διεύθυνση API (endpoint)", "endpoint_url_test": "Έλεγχος διεύθυνσης API",
        "landing_page_test": "Έλεγχος σελίδας", "format": "Μορφή", "landing_page": "Σελίδα",
        "format_vocabulary": "Μορφή από λεξιλόγιο", "conforms_to": "Συμμόρφωση με πρότυπο",
        "endpoint_description": "Περιγραφή του API", "serves_dataset": "Σύνολο που εξυπηρετεί", "publisher": "Εκδότης",
        "license": "Άδεια", "license_vocabulary": "Άδεια από λεξιλόγιο", "description": "Περιγραφή",
        "access_rights": "Δικαιώματα πρόσβασης", "documentation": "Τεκμηρίωση",
    },
}
BANDS_GREEK = {"Excellent": "Εξαιρετική", "Good": "Καλή", "Sufficient": "Επαρκής"}


def indicators_text() -> str:
    """The table of the indicators of the methodology, with their names in Greek, written from aiready/mqa.py."""
    lines = [
        "# Indicators of the MQA",
        "",
        f"The {sum(len(items) for items in mqa.CLASSES.values())} indicators of the current methodology of data.europa.eu "
        f"({mqa.METHOD_URL}), as `scripts/mqa.py` defines them, with the names to use in Greek. Each class scores the "
        f"weights of the indicators it meets, at most {mqa.MAXIMUM}. What the export of data.gov.gr writes for each "
        "indicator is in `mapping.md`.",
        "",
        "Bands of the final score: " + ", ".join(
            f"{name} ({BANDS_GREEK[name]}) from {lower}" for lower, name in mqa.BANDS) + ".",
    ]
    for name, definitions in mqa.CLASSES.items():
        lines += ["", f"## {name.capitalize()}", "", "| Key | Indicator | Property | Weight | Greek |",
                  "| --- | --- | --- | --- | --- |"]
        for item in definitions:
            lines.append(f"| `{item.key}` | {item.label} | {item.prop} | {item.weight} | {GREEK[name][item.key]} |")
    lines.append("")
    return "\n".join(lines)


def unix_lines(content: bytes) -> bytes:
    """The content with line ends of one kind, so that a checkout that converts them changes nothing."""
    return content.replace(b"\r\n", b"\n")


def expected_files() -> dict:
    """Relative path in the skill folder -> bytes, for every file that the build writes."""
    files = {relative: unix_lines(source.read_bytes()) for relative, source in COPIES.items()}
    files["references/indicators.md"] = indicators_text().encode("utf-8")
    return files


def skill_files() -> dict:
    """Relative path -> bytes of every file of the skill folder, caches left out."""
    found = {}
    for path in sorted(SKILL_DIR.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            found[path.relative_to(SKILL_DIR).as_posix()] = unix_lines(path.read_bytes())
    return found


def archive_bytes(files: dict) -> bytes:
    """The skill folder as a zip archive that depends only on its files: stored without compression (the output of a
    compression library differs between its versions), in a fixed order, with fixed dates, system and attributes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for relative in sorted(files):
            info = zipfile.ZipInfo(f"{SKILL_NAME}/{relative}", date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = UNIX
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[relative])
    return buffer.getvalue()


def archive_contents(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def packed_files() -> dict:
    """Name in the archive -> bytes, for every file of the skill folder."""
    return {f"{SKILL_NAME}/{relative}": content for relative, content in skill_files().items()}


def archive_is_current() -> bool:
    """True when the archive exists and holds exactly the files of the skill folder."""
    return ARCHIVE.is_file() and archive_contents(ARCHIVE) == packed_files()


def archive_note() -> str:
    """One line on the archive: its SHA-256 and whether a new build on this system gives the same bytes."""
    if not ARCHIVE.is_file():
        return f"{ARCHIVE.relative_to(ROOT).as_posix()}: missing"
    stored = ARCHIVE.read_bytes()
    same = archive_bytes(skill_files()) == stored
    return (f"{ARCHIVE.relative_to(ROOT).as_posix()}: SHA-256 {hashlib.sha256(stored).hexdigest()}; a new build gives "
            + ("the same bytes." if same else "other bytes for the same files."))


def check() -> list[str]:
    """Differences between the sources and the skill folder or its archive; empty when the build is up to date."""
    problems = []
    current = skill_files()
    for relative, content in expected_files().items():
        if current.get(relative) != content:
            problems.append(f"{SKILL_NAME}/{relative} differs from its source")
    if not ARCHIVE.is_file():
        problems.append(f"{ARCHIVE.relative_to(ROOT).as_posix()} is missing")
    elif not archive_is_current():
        problems.append(f"{ARCHIVE.relative_to(ROOT).as_posix()} differs from the skill folder")
    return problems


def build() -> list[str]:
    written = []
    for relative, content in expected_files().items():
        target = SKILL_DIR / relative
        if not target.is_file() or unix_lines(target.read_bytes()) != content:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            written.append(target.relative_to(ROOT).as_posix())
    if not archive_is_current():
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        ARCHIVE.write_bytes(archive_bytes(skill_files()))
        written.append(ARCHIVE.relative_to(ROOT).as_posix())
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build of the skill mqa-check from the sources of the repository.")
    parser.add_argument("--check", action="store_true", help="report what is out of date and change nothing")
    args = parser.parse_args(argv)
    if args.check:
        problems = check()
        for problem in problems:
            print(problem)
        print("The skill is up to date." if not problems else f"{len(problems)} difference(s).")
        print(archive_note())
        return 1 if problems else 0
    written = build()
    for path in written:
        print(f"Written: {path}")
    print("The skill is up to date." if not written else f"{len(written)} file(s) written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
