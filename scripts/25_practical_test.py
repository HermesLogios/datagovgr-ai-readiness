"""Practical test of the study on S07, one of the two ready datasets of the sample.

Three steps, each recorded with what worked and what did not:

1. The records are loaded through the Croissant description of the dataset written by `10_croissant_checks.py`,
   with the mlcroissant library, from the file of the download test; the portal is not called. In a temporary copy
   of the description the address of the file points to the local file, whose SHA-256 must be the one that the
   description records. Every loaded record is compared with its row in the file.
2. Every record becomes one chunk of text with the names of its columns ("column: value | column: value | ..."),
   the form of a record for retrieval in criterion AI5.
3. Ten questions with a known place in the file are run against a BM25 index of the chunks, in three settings of
   the text: as it is, in lower case; without accents; without accents and with words cut to their first four
   letters. For a question about one record the rank of that record is reported (a tie counts against it); for a
   question that needs several records, how many of them are among the first five chunks.

No language model is used: the test measures the retrieval step of a RAG system. In some records the dataset
reports a single producer together with the quantity and the value (DECISIONS.md #43), so that, by #29, no value
of a record is written anywhere: the questions name only the regional unit, the year, the month and the kind of
milk, and the records are identified by their row number in the file.

Usage:
    python scripts/25_practical_test.py --croissant outputs/croissant_2026-10-24/S07.json
        --file data/raw/resources/S07/r001_8a17d69a.csv --out outputs/practical_test_2026-10-24
"""
import argparse
import csv
import hashlib
import json
import logging
import math
import re
import tempfile
import time
import unicodedata
from collections import Counter
from pathlib import Path

RECORD_SET = "records"
TOP = 5
BM25_K1 = 1.5
BM25_B = 0.75
PREFIX_LETTERS = 4
SETTINGS = ("as is", "no accents", "no accents, 4 letters")
DODECANESE = "ΔΩΔΕΚΑΝΗΣΟΥ"

QUESTIONS = [
    {"id": "P01", "kind": "one record", "unit": "ΣΕΡΡΩΝ", "year": 2024, "month": 3, "milk": "Πρόβειο",
     "text": "Πόσα κιλά πρόβειο γάλα παραδόθηκαν στην Περιφερειακή Ενότητα Σερρών τον Μάρτιο του 2024;"},
    {"id": "P02", "kind": "one record", "unit": "ΛΑΡΙΣΑΣ", "year": 2023, "month": 1, "milk": "Αγελαδινό",
     "text": "Πόσοι παραγωγοί παρέδωσαν αγελαδινό γάλα στη Λάρισα τον Ιανουάριο του 2023;"},
    {"id": "P03", "kind": "one record", "unit": "ΗΡΑΚΛΕΙΟΥ", "year": 2025, "month": 8, "milk": "Γίδινο",
     "text": "Ποια ήταν η μέση τιμή του γίδινου γάλακτος στο Ηράκλειο τον Αύγουστο του 2025;"},
    {"id": "P04", "kind": "one record", "unit": "ΑΙΤΩΛΟΑΚΑΡΝΑΝΙΑΣ", "year": 2022, "month": 4, "milk": "Πρόβειο",
     "text": "Ποια ήταν η αξία του πρόβειου γάλακτος που παραδόθηκε στην Αιτωλοακαρνανία τον Απρίλιο του 2022;"},
    {"id": "P05", "kind": "one record", "unit": "ΙΩΑΝΝΙΝΩΝ", "year": 2021, "month": 5, "milk": "Πρόβειο",
     "text": "Πόσο βιολογικό πρόβειο γάλα παραδόθηκε στα Ιωάννινα τον Μάιο του 2021;"},
    {"id": "P06", "kind": "one record", "unit": "ΔΡΑΜΑΣ", "year": 2020, "month": 12, "milk": "Αγελαδινό",
     "text": "Πόσο αγελαδινό γάλα παραδόθηκε στη Δράμα τον Δεκέμβριο του 2020;"},
    {"id": "P07", "kind": "one record", "unit": "ΧΑΝΙΩΝ", "year": 2026, "month": 6, "milk": "Γίδινο",
     "text": "Πόσο γίδινο γάλα παραδόθηκε στα Χανιά τον Ιούνιο του 2026;"},
    {"id": "P08", "kind": "area not in the data", "unit": None, "year": 2025, "month": 5, "milk": "Γίδινο",
     "text": "Πόσο γίδινο γάλα παραδόθηκε στη Ρόδο τον Μάιο του 2025;"},
    {"id": "P09", "kind": "several records", "unit": None, "year": 2024, "month": 3, "milk": "Πρόβειο",
     "text": "Πόσο πρόβειο γάλα παραδόθηκε σε όλη την Ελλάδα τον Μάρτιο του 2024;"},
    {"id": "P10", "kind": "several records", "unit": "ΛΑΡΙΣΑΣ", "year": 2025, "month": None, "milk": "Αγελαδινό",
     "text": "Ποιον μήνα του 2025 παραδόθηκε το περισσότερο αγελαδινό γάλα στη Λάρισα;"},
]

COLUMN_UNIT = "Περιφερειακή Ενότητα"
COLUMN_YEAR = "Έτος"
COLUMN_MONTH = "Μήνας ID"
COLUMN_MILK = "Είδος Γάλακτος"
COLUMN_PRODUCERS = ("Πλήθος Παραγωγών Σύνολο", "Πλήθος Παραγωγών Βιολογικό", "Πλήθος Παραγωγών Συμβατικό")
COLUMN_QUANTITY = ("Ποσότητα Σύνολο (Kg)", "Ποσότητα Βιολογικό (Kg)", "Ποσότητα Συμβατικό (Kg)")


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def field_columns(description: dict) -> list[tuple[str, str, str]]:
    """The fields of the record set: (field id, column of the file, declared data type)."""
    record_set = next(item for item in description["recordSet"] if item.get("@id") == RECORD_SET)
    return [(field["@id"].split("/")[-1], field["source"]["extract"]["column"], field.get("dataType", ""))
            for field in record_set["field"]]


def plain_value(value) -> str:
    """A value of a loaded record as text: bytes decoded, whole floats without a decimal part."""
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def load_with_croissant(description_path: Path, data_file: Path) -> dict:
    """Loads the records through the Croissant description, with the file address pointing to the local file."""
    import mlcroissant as mlc

    description = json.loads(description_path.read_text(encoding="utf-8"))
    files = description["distribution"]
    assert len(files) == 1, "the test expects a description with one file"
    expected_sha = files[0].get("sha256", "")
    found_sha = file_sha256(data_file)
    result = {"sha256_expected": expected_sha, "sha256_found": found_sha, "sha256_same": expected_sha == found_sha,
              "fields": field_columns(description), "warnings": [], "errors": [], "records": []}
    if not result["sha256_same"]:
        result["errors"].append("the file is not the file of the description")
        return result
    validation_messages: list[str] = []

    class Collector(logging.Handler):
        def emit(self, record):
            validation_messages.append(record.getMessage())

    collector = Collector(level=logging.WARNING)
    logging.getLogger("absl").addHandler(collector)
    with tempfile.TemporaryDirectory() as folder:
        local_copy = Path(folder) / description_path.name
        files[0]["contentUrl"] = str(data_file.resolve())
        local_copy.write_text(json.dumps(description, ensure_ascii=False), encoding="utf-8")
        start = time.perf_counter()
        try:
            dataset = mlc.Dataset(jsonld=str(local_copy))
            result["records"] = [dict(record) for record in dataset.records(record_set=RECORD_SET)]
        except Exception as error:  # the failure itself is a result of the test
            result["errors"].append(f"{type(error).__name__}: {error}")
        result["seconds"] = round(time.perf_counter() - start, 1)
    logging.getLogger("absl").removeHandler(collector)
    for message in validation_messages:
        for line in message.splitlines():
            line = line.strip(" -")
            if "is recommended" in line or "warning" in line.lower() and "Found the following" not in line:
                result["warnings"].append(line)
    return result


def read_rows(data_file: Path) -> list[dict]:
    with open(data_file, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def compare_with_file(records: list[dict], rows: list[dict], fields: list[tuple[str, str, str]]) -> dict:
    """Counts the loaded records whose every field equals the cell of the file in the same position."""
    mismatched_records, mismatched_cells = 0, 0
    for record, row in zip(records, rows):
        wrong = 0
        for field_id, column, data_type in fields:
            loaded = next(value for key, value in record.items() if key.split("/")[-1] == field_id)
            cell = row[column]
            if data_type.endswith("Integer"):
                same = loaded == int(cell)
            elif data_type.endswith("Float"):
                same = math.isclose(float(loaded), float(cell), rel_tol=0, abs_tol=1e-9)
            else:
                same = plain_value(loaded) == cell
            wrong += not same
        mismatched_cells += wrong
        mismatched_records += wrong > 0
    return {"records_compared": min(len(records), len(rows)), "records_with_difference": mismatched_records,
            "cells_with_difference": mismatched_cells, "same_number": len(records) == len(rows)}


def chunk_text(record: dict, fields: list[tuple[str, str, str]]) -> str:
    """One record as one chunk: the name of every column with its value."""
    parts = []
    for field_id, column, _ in fields:
        value = next(value for key, value in record.items() if key.split("/")[-1] == field_id)
        parts.append(f"{column}: {plain_value(value)}")
    return " | ".join(parts)


def remove_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return unicodedata.normalize("NFC", "".join(char for char in decomposed if not unicodedata.combining(char)))


def tokens(text: str, setting: str) -> list[str]:
    """The words of a text in one of the three settings."""
    text = text.lower()
    if setting != "as is":
        text = remove_accents(text).replace("ς", "σ")
    words = re.findall(r"\w+", text)
    if setting == "no accents, 4 letters":
        words = [word[:PREFIX_LETTERS] if word.isalpha() else word for word in words]
    return words


class BM25:
    """Okapi BM25 over a list of token lists."""

    def __init__(self, documents: list[list[str]], k1: float = BM25_K1, b: float = BM25_B):
        self.k1, self.b = k1, b
        self.frequencies = [Counter(document) for document in documents]
        self.lengths = [len(document) for document in documents]
        self.average_length = sum(self.lengths) / len(documents)
        document_frequency = Counter(word for document in documents for word in set(document))
        total = len(documents)
        self.idf = {word: math.log((total - count + 0.5) / (count + 0.5) + 1) for word, count in
                    document_frequency.items()}

    def scores(self, query: list[str]) -> list[float]:
        result = []
        for frequency, length in zip(self.frequencies, self.lengths):
            score = 0.0
            for word in query:
                if word in frequency:
                    count = frequency[word]
                    score += self.idf[word] * count * (self.k1 + 1) / (
                        count + self.k1 * (1 - self.b + self.b * length / self.average_length))
            result.append(score)
        return result


def rank_of(scores: list[float], position: int) -> tuple[int, int]:
    """Rank of one document, counting every other document with an equal score as ranked before it; and the ties."""
    own = scores[position]
    higher = sum(1 for score in scores if score > own)
    ties = sum(1 for index, score in enumerate(scores) if score == own and index != position)
    return higher + ties + 1, ties


def top_positions(scores: list[float], count: int = TOP) -> list[int]:
    return sorted(range(len(scores)), key=lambda index: (-scores[index], index))[:count]


def needed_rows(question: dict, rows: list[dict]) -> list[int]:
    """Positions of the rows that answer the question, by its unit, year, month and kind of milk."""
    positions = []
    for index, row in enumerate(rows):
        if question["unit"] is not None and row[COLUMN_UNIT] != question["unit"]:
            continue
        if int(row[COLUMN_YEAR]) != question["year"] or row[COLUMN_MILK] != question["milk"]:
            continue
        if question["month"] is not None and int(row[COLUMN_MONTH]) != question["month"]:
            continue
        positions.append(index)
    if question["kind"] == "area not in the data":
        return []
    return positions


def run_questions(chunks: list[str], rows: list[dict]) -> list[dict]:
    results = []
    indexes = {setting: BM25([tokens(chunk, setting) for chunk in chunks]) for setting in SETTINGS}
    for question in QUESTIONS:
        needed = needed_rows(question, rows)
        if question["kind"] == "one record":
            assert len(needed) == 1, (question["id"], len(needed))
        line = {"id": question["id"], "kind": question["kind"], "question": question["text"],
                "unit": question["unit"] or "", "year": question["year"], "month": question["month"] or "",
                "kind_of_milk": question["milk"], "records_needed": len(needed),
                "rows": ";".join(rows[index]["_id"] for index in needed)}
        for setting in SETTINGS:
            scores = indexes[setting].scores(tokens(question["text"], setting))
            top = top_positions(scores)
            label = setting.replace(", ", "_").replace(" ", "_")
            if question["kind"] == "one record":
                rank, ties = rank_of(scores, needed[0])
                line[f"{label}_rank"] = rank
                line[f"{label}_ties"] = ties
                line[f"{label}_hit_at_1"] = rank == 1
                line[f"{label}_hit_at_{TOP}"] = rank <= TOP
            elif question["kind"] == "several records":
                line[f"{label}_needed_in_top_{TOP}"] = sum(1 for index in top if index in set(needed))
            else:
                line[f"{label}_dodecanese_in_top_{TOP}"] = sum(1 for index in top if rows[index][COLUMN_UNIT] == DODECANESE)
                line[f"{label}_other_areas_in_top_{TOP}"] = sum(
                    1 for index in top
                    if rows[index][COLUMN_UNIT] != DODECANESE and int(rows[index][COLUMN_YEAR]) == question["year"]
                    and int(rows[index][COLUMN_MONTH]) == question["month"] and rows[index][COLUMN_MILK] == question["milk"])
        results.append(line)
    return results


def consistency(rows: list[dict]) -> dict:
    """Counts only: the producers and quantities of the total against organic plus conventional, and the units."""
    def number(text: str) -> float:
        return float(text) if text else 0.0

    producers_differ = [row for row in rows
                        if number(row[COLUMN_PRODUCERS[0]]) != number(row[COLUMN_PRODUCERS[1]]) + number(row[COLUMN_PRODUCERS[2]])]
    return {
        "rows": len(rows),
        "producers_total_differs": len(producers_differ),
        "producers_total_greater": sum(1 for row in producers_differ
                                       if number(row[COLUMN_PRODUCERS[0]]) > number(row[COLUMN_PRODUCERS[1]]) + number(row[COLUMN_PRODUCERS[2]])),
        "quantity_total_differs": sum(1 for row in rows if abs(number(row[COLUMN_QUANTITY[0]])
                                      - number(row[COLUMN_QUANTITY[1]]) - number(row[COLUMN_QUANTITY[2]])) > 0.5),
        "units": len({row[COLUMN_UNIT] for row in rows}),
        "dodecanese_present": any(row[COLUMN_UNIT] == DODECANESE for row in rows),
        "periods": len({(row[COLUMN_YEAR], row[COLUMN_MONTH]) for row in rows}),
    }


def write_outputs(out: Path, load: dict, comparison: dict, results: list[dict], checks: dict,
                  versions: dict, chunk_count: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "questions.csv", "w", encoding="utf-8", newline="") as handle:
        columns = list(dict.fromkeys(key for line in results for key in line))
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(results)
    one = [line for line in results if line["kind"] == "one record"]
    lines = [
        "# Practical test on S07: Croissant loading and retrieval",
        "",
        "Dataset: S07, \"Διαχείριση Στοιχείων Παραγωγής Νωπού Γάλακτος\" (https://data.gov.gr/dataset/"
        "diacheirisi-stoicheion-paragogis-nopoy-galaktos). No value of a record is written here (DECISIONS.md #29, #43).",
        "",
        f"Libraries: mlcroissant {versions.get('mlcroissant', '?')}, pandas {versions.get('pandas', '?')}, "
        f"Python {versions.get('python', '?')}.",
        "",
        "## 1. Loading through the Croissant description",
        "",
        f"- SHA-256 of the file equal to the one in the description: {'yes' if load['sha256_same'] else 'no'} "
        f"({load['sha256_found'][:12]}...).",
        f"- Records loaded: {len(load['records'])}; rows of the file: {comparison['records_compared'] if comparison else 0}"
        f"{'' if not comparison or comparison['same_number'] else ' (different numbers)'}.",
        f"- Fields of the description: {len(load['fields'])}; declared types: "
        + ", ".join(f"{name.split(':')[-1]} {count}" for name, count in sorted(Counter(t for _, _, t in load['fields']).items())) + ".",
        f"- Records with any difference from the file: {comparison['records_with_difference'] if comparison else 'n/a'}; "
        f"cells with a difference: {comparison['cells_with_difference'] if comparison else 'n/a'}.",
        f"- Seconds: {load.get('seconds', 'n/a')}.",
        f"- Warnings of the validation: {len(load['warnings'])}" + ("" if not load["warnings"] else ": " + "; ".join(load["warnings"])) + ".",
        f"- Errors: {len(load['errors'])}" + ("" if not load["errors"] else ": " + "; ".join(load["errors"])) + ".",
        "",
        "## 2. Chunks",
        "",
        f"- Chunks: {chunk_count}, one per record, in the form "
        "\"Έτος: <year> | Μήνας ID: <number> | Μήνας: <name> | Περιφερειακή Ενότητα: <unit> | ... | "
        "Μέση τιμή Συμβατικό (€/Kg): <price>\", with the 18 columns of the description.",
        "",
        "## 3. Questions",
        "",
        f"BM25 (k1 {BM25_K1}, b {BM25_B}); a tie counts against the record; words cut to {PREFIX_LETTERS} letters in the third setting.",
        "",
        "| Question | Kind | As is | No accents | No accents, 4 letters |",
        "| --- | --- | --- | --- | --- |",
    ]
    for line in results:
        cells = []
        for setting in SETTINGS:
            label = setting.replace(", ", "_").replace(" ", "_")
            if line["kind"] == "one record":
                cells.append(f"rank {line[f'{label}_rank']}")
            elif line["kind"] == "several records":
                cells.append(f"{line[f'{label}_needed_in_top_{TOP}']} of {line['records_needed']} in the first {TOP}")
            else:
                cells.append(f"Dodecanese in the first {TOP}: {line[f'{label}_dodecanese_in_top_{TOP}']}; other areas, "
                             f"same month and milk: {line[f'{label}_other_areas_in_top_{TOP}']}")
        lines.append(f"| {line['id']} | {line['kind']} | " + " | ".join(cells) + " |")
    lines += ["", "Questions about one record:"]
    for setting in SETTINGS:
        label = setting.replace(", ", "_").replace(" ", "_")
        hits_1 = sum(1 for line in one if line[f"{label}_hit_at_1"])
        hits_5 = sum(1 for line in one if line[f"{label}_hit_at_{TOP}"])
        lines.append(f"- {setting}: first {hits_1} of {len(one)}; among the first {TOP} {hits_5} of {len(one)}.")
    lines += [
        "",
        "## 4. Observations on the data (counts only)",
        "",
        f"- Rows: {checks['rows']}; periods (year and month): {checks['periods']}; distinct values of the regional "
        f"unit: {checks['units']}; the Dodecanese appear as one value: {'yes' if checks['dodecanese_present'] else 'no'}.",
        f"- Rows where the total of producers differs from organic plus conventional: {checks['producers_total_differs']}"
        f" (total greater than the sum: {checks['producers_total_greater']}).",
        f"- Rows where the total quantity differs from organic plus conventional: {checks['quantity_total_differs']}.",
        "",
    ]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--croissant", required=True, type=Path, help="Croissant description of S07")
    parser.add_argument("--file", required=True, type=Path, help="the file of S07 from the download test")
    parser.add_argument("--out", required=True, type=Path, help="output folder")
    arguments = parser.parse_args()

    import importlib.metadata
    import platform
    versions = {"python": platform.python_version()}
    for library in ("mlcroissant", "pandas"):
        try:
            versions[library] = importlib.metadata.version(library)
        except importlib.metadata.PackageNotFoundError:
            versions[library] = "not installed"

    load = load_with_croissant(arguments.croissant, arguments.file)
    rows = read_rows(arguments.file)
    comparison = compare_with_file(load["records"], rows, load["fields"]) if load["records"] else None
    source = load["records"] if load["records"] else None
    if source is None:
        print("Croissant loading failed:", "; ".join(load["errors"]))
        write_outputs(arguments.out, load, comparison, [], consistency(rows), versions, 0)
        return
    chunks = [chunk_text(record, load["fields"]) for record in source]
    results = run_questions(chunks, rows)
    write_outputs(arguments.out, load, comparison, results, consistency(rows), versions, len(chunks))
    print(f"records loaded: {len(load['records'])}; records with a difference: {comparison['records_with_difference']}")
    for line in results:
        print(line["id"], line["kind"], {key: value for key, value in line.items() if key.endswith(("rank", f"top_{TOP}"))})
    print("written:", arguments.out / "questions.csv", "and", arguments.out / "summary.md")


if __name__ == "__main__":
    main()
