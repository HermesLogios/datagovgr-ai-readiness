r"""
21_mqa.py
Phase 3, Metadata Quality Assessment (MQA): the scores of the current methodology of data.europa.eu (0 to 7.5),
computed by this project on a snapshot of the catalogue with aiready/mqa.py and the rules of criteria/mqa_mapping.md,
approved by the reviewer on 2026-11-29, with the corrections of 2026-11-30 (empty text of distributions; data
services that the export describes; the field url as access URL when both addresses are empty). The scores add to the
assessment of the project; no score of the grid of criteria changes (rule eta).

What it does, in order:
  1. Reads the reference lists (data/reference, written by 20_mqa_reference.py) and the conversions of formats
     (criteria/mqa_format_mapping.csv).
  2. Scores every record of the snapshot (datasets, data services and decisions, all written by the export of the
     portal as datasets): the 18 indicators of the dataset, the 20 of every distribution, the data services of the
     distributions (addresses written alone, data services of the portal, the API of the DataStore), the final score
     and its band. The data services of the portal are read from the records of type data-service of the snapshot.
  3. Measures the effect of every rule that the reviewer set (proposals 4, 5, 6 and 8 of 2026-11-29, and the
     corrections of 2026-11-30 on data services and on the access URL) by scoring the catalogue again with that rule
     switched off.
  4. Writes:
       - data/processed/mqa_records_<date>.csv, one row per record, with the keys for the comparison with
         data.europa.eu (identifiers and landing page);
       - data/processed/mqa_distributions_<date>.csv.gz, one row per distribution;
       - outputs/mqa_<date>/summary.md and summary.json: catalogue score, bands, scores by kind of record, coverage
         of every indicator, data services by origin, bases of the accessibility tests, effect of the rules, the 36
         datasets of the sample next to their readiness group;
     and prints the SHA-256 of every output.

Usage (from the project root, with the .venv activated), after 20_mqa_reference.py:
    python scripts\21_mqa.py
    python scripts\21_mqa.py --snapshot data\raw\catalog_2026-11-25.jsonl.gz

Only the snapshot and the tables of the repository are read; no request is sent to the portal or to any other site.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
from dataclasses import asdict, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aiready import mqa  # noqa: E402

RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
REFERENCE_DIR = ROOT / "data" / "reference"
SAMPLE_FILE = PROCESSED_DIR / "sample.csv"
ASSESSMENT_FILE = PROCESSED_DIR / "assessment_2026-10-24.csv"
DEFAULT_SNAPSHOT = RAW_DIR / "catalog_2026-10-24.jsonl.gz"
PORTAL_DATASET = "https://data.gov.gr/dataset/"
RULES = (
    ("embedded_services", "(4) an access-service address written alone counts as a data service with score 0"),
    ("described_services", "(correction of 2026-11-30) the data services that the export describes: the data "
                           "services of the portal and the API of the DataStore"),
    ("access_url_fallback", "(correction of 2026-11-30) the field url is the access URL when access_url and "
                            "download_url are both empty"),
    ("portal_page_accessible", "(5) the page of the dataset on the portal counts as accessible"),
    ("blank_is_set", "(6) a value of spaces only counts as set"),
    ("format_synonyms", "(8) the conversions of formats made by the export"),
)


def relative(path: Path) -> str:
    """The path from the root of the project when it is inside it."""
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def snapshot_date(path: Path) -> str:
    found = re.search(r"(\d{4}-\d{2}-\d{2})", path.name)
    if not found:
        raise SystemExit(f"No date in the name of the snapshot: {path.name}")
    return found.group(1)


def number(value: float | None, digits: int = 4) -> str:
    return "" if value is None else f"{value:.{digits}f}"


def flag(value: bool) -> int:
    return 1 if value else 0


def match_keys(record: dict) -> str:
    """Values that the export may write as dct:identifier, which data.europa.eu uses in the address of the dataset."""
    keys = [record.get("id"), record.get("name")]
    for extra in record.get("extras") or []:
        if isinstance(extra, dict) and extra.get("key") in ("identifier", "guid", "harvest_guid"):
            keys.append(extra.get("value"))
    seen = []
    for key in keys:
        if isinstance(key, str) and key.strip() and key.strip() not in seen:
            seen.append(key.strip())
    return "|".join(seen)


def landing_pages(record: dict) -> str:
    value = record.get("landing_page")
    pages = [item.strip() for item in (value if isinstance(value, list) else [value]) if isinstance(item, str) and item.strip()]
    return "|".join(pages) if pages else PORTAL_DATASET + str(record.get("name") or "")


def record_row(record: dict, result: mqa.RecordResult) -> dict:
    row = {
        "name": result.name,
        "id": result.record_id,
        "kind": result.kind,
        "title": result.title,
        "organisation": (record.get("organization") or {}).get("title") or "",
        "dataset_score": number(result.dataset.score),
        "distributions": len(result.distributions),
        "distribution_mean": number(result.distribution_mean),
        "services": len(result.services),
        "address_services": sum(1 for item in result.services if item.origin == mqa.ORIGIN_ADDRESS),
        "described_services": sum(1 for item in result.services if item.origin != mqa.ORIGIN_ADDRESS),
        "service_mean": number(result.service_mean),
        "final": number(result.final),
        "band": result.band,
        "excluded": flag(result.excluded),
    }
    for item in mqa.DATASET_INDICATORS:
        row["ds_" + item.key] = flag(result.dataset.indicators[item.key])
    row["match_keys"] = match_keys(record)
    row["landing_pages"] = landing_pages(record)
    return row


RECORD_COLUMNS = (["name", "id", "kind", "title", "organisation", "dataset_score", "distributions", "distribution_mean",
                   "services", "address_services", "described_services", "service_mean", "final", "band", "excluded"]
                  + ["ds_" + item.key for item in mqa.DATASET_INDICATORS] + ["match_keys", "landing_pages"])
DISTRIBUTION_COLUMNS = (["name", "resource_id", "score"] + ["dist_" + item.key for item in mqa.DISTRIBUTION_INDICATORS]
                        + ["format_kind", "format_value", "access_url_test_basis", "download_url_test_basis"])


def distribution_rows(result: mqa.RecordResult) -> list[dict]:
    rows = []
    for entity in result.distributions:
        row = {"name": result.name, "resource_id": entity.key, "score": number(entity.score)}
        for item in mqa.DISTRIBUTION_INDICATORS:
            row["dist_" + item.key] = flag(entity.indicators[item.key])
        row.update({"format_kind": entity.format_kind, "format_value": entity.format_value,
                    "access_url_test_basis": entity.basis.get("access_url_test", ""),
                    "download_url_test_basis": entity.basis.get("download_url_test", "")})
        rows.append(row)
    return rows


def write_csv(path: Path, columns: list[str], rows: list[dict], compressed: bool = False) -> None:
    """A table in UTF-8; compressed without a date or a name in the gzip header, so that a new run gives the same bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if compressed:
        with open(path, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as packed, \
                io.TextIOWrapper(packed, encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        return
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def share(met: int, total: int) -> str:
    return f"{100 * met / total:.1f}%" if total else "-"


def md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def build_summary(date: str, summary: dict, effects: list, sample_rows: list, references: dict, options: mqa.Options) -> str:
    lines = [
        f"# MQA of the catalogue, snapshot of {date}",
        "",
        f"Current methodology of data.europa.eu ({mqa.METHOD_URL}): every dataset, distribution and data service scores "
        "the weights of the indicators it meets (1, 0.5 or 0.25), at most 7.5; the final score of a dataset is the mean "
        "of its own score, the mean of its distributions and the mean of its embedded data services, counting the groups "
        "present; the catalogue score is the mean of the final scores. The indicators are measured on what the DCAT-AP "
        "export of the portal writes (criteria/mqa_mapping.md, approved on 2026-11-29, with the corrections of "
        "2026-11-30); every record of the catalogue is scored as a dataset, as the export writes it.",
        "",
        "## Catalogue",
        "",
        "| What | Value |",
        "| --- | --- |",
        f"| Records scored | {summary['records'] - summary['excluded']:,} |",
        f"| Catalogue score (0 to 7.5) | {summary['catalogue_score']:.2f} |",
        f"| Mean score of the datasets / of the distributions | {summary['dataset_mean']:.2f} / {summary['distribution_mean']:.2f} |",
        f"| Distributions / embedded data services (records with one) | {summary['distributions']:,} / "
        f"{summary['services']:,} ({summary['records_with_services']:,}) |",
        "",
        "| Band | Records | Share |",
        "| --- | --- | --- |",
    ]
    counted = summary["records"] - summary["excluded"]
    for name in ("Excellent", "Good", "Sufficient"):
        lines.append(f"| {name} | {summary['bands'][name]:,} | {share(summary['bands'][name], counted)} |")
    lines += ["", "| Kind of record | Records | Mean final score |", "| --- | --- | --- |"]
    for kind, values in summary["kinds"].items():
        lines.append(f"| {kind} | {values['records']:,} | {values['mean']:.2f} |")
    lines += ["", "| Origin of the embedded data services | Data services | Records |", "| --- | --- | --- |"]
    for origin, values in summary["service_origins"].items():
        lines.append(f"| {origin} | {values['services']:,} | {values['records']:,} |")
    for title, key in (("Indicators of the dataset", "dataset"), ("Indicators of the distribution", "distribution"),
                       ("Indicators of the embedded data services", "data service")):
        lines += ["", f"## {title}", "", "| Indicator | Weight | Met | Of | Coverage |", "| --- | --- | --- | --- | --- |"]
        for values in summary["coverage"][key].values():
            lines.append(f"| {values['label']} | {values['weight']} | {values['met']:,} | {values['total']:,} | "
                         f"{share(values['met'], values['total'])} |")
    lines += ["", "## Bases of the accessibility tests", "",
              "| Test | Basis | Distributions or data services |", "| --- | --- | --- |"]
    for bases_key in ("test_bases", "service_test_bases"):
        for test, bases in summary[bases_key].items():
            for basis, count in sorted(bases.items(), key=lambda item: -item[1]):
                lines.append(f"| {test} | {basis} | {count:,} |")
    lines += ["", "## Effect of the rules set by the reviewer", "",
              "The catalogue score with each rule switched off, all other rules kept.", "",
              "| Rule | Catalogue score without the rule |", "| --- | --- |"]
    for label, value in effects:
        lines.append(f"| {md_cell(label)} | {value:.2f} |")
    lines += ["", "## The 36 datasets of the sample", "",
              "| Sample | Dataset | Final score | Band | Dataset score | Distributions (mean) | Data services (mean) | "
              "Readiness group |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in sample_rows:
        lines.append(f"| {row['sample_id']} | [{md_cell(row['title'])}]({PORTAL_DATASET}{row['name']}) | {row['final']} | "
                     f"{row['band']} | {row['dataset_score']} | {row['distributions']} ({row['distribution_mean'] or '-'}) | "
                     f"{row['services']} ({row['service_mean'] or '-'}) | {row['readiness_group']} |")
    lines += ["", "## Reference lists", "", "| File | SHA-256 |", "| --- | --- |"]
    for name, digest in references.items():
        lines.append(f"| {name} | `{digest}` |")
    lines += ["", "Rules: " + ", ".join(f"{name}={getattr(options, name)}" for name, _ in RULES) + ".", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MQA scores of a snapshot of the catalogue.")
    parser.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT, help="catalogue snapshot (.jsonl.gz)")
    parser.add_argument("--reference", type=Path, default=REFERENCE_DIR, help="folder of the reference lists")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    snapshot = args.snapshot if args.snapshot.is_absolute() else ROOT / args.snapshot
    date = snapshot_date(snapshot)
    format_mapping = ROOT / "criteria" / mqa.FORMAT_MAPPING_FILE
    try:
        reference = mqa.load_reference(args.reference, format_mapping)
    except FileNotFoundError as error:
        print(f"{error}. Run scripts\\20_mqa_reference.py first.", file=sys.stderr)
        return 1
    options = mqa.Options()
    records = mqa.read_records(snapshot)
    results = mqa.assess_catalogue(records, reference, options)
    summary = mqa.summarise(results)
    effects = []
    for name, label in RULES:
        changed = replace(options, **{name: False})
        score = mqa.summarise(mqa.assess_catalogue(records, reference, changed))["catalogue_score"]
        effects.append((label, score))

    record_rows = [record_row(record, result) for record, result in zip(records, results)]
    distribution_table = [row for result in results for row in distribution_rows(result)]
    by_name = {row["name"]: row for row in record_rows}
    groups = {row["sample_id"]: row["readiness_group"] for row in read_table(ASSESSMENT_FILE)}
    sample_rows = []
    for row in read_table(SAMPLE_FILE):
        scored = by_name.get(row["name"])
        if scored:
            sample_rows.append({**scored, "sample_id": row["sample_id"], "title": row["title"],
                                "readiness_group": groups.get(row["sample_id"], "")})
    references = {path.name: sha256(path) for path in sorted(args.reference.glob("*.csv"))}
    references[format_mapping.name] = sha256(format_mapping)

    records_path = PROCESSED_DIR / f"mqa_records_{date}.csv"
    distributions_path = PROCESSED_DIR / f"mqa_distributions_{date}.csv.gz"
    out = OUT_DIR / f"mqa_{date}"
    write_csv(records_path, RECORD_COLUMNS, record_rows)
    write_csv(distributions_path, DISTRIBUTION_COLUMNS, distribution_table, compressed=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.md").write_text(build_summary(date, summary, effects, sample_rows, references, options),
                                    encoding="utf-8", newline="\n")
    document = {"snapshot": snapshot.name, "method": mqa.METHOD_URL, "options": asdict(options), "summary": summary,
                "effects": [{"rule": label, "catalogue_score": value} for label, value in effects],
                "references": references}
    (out / "summary.json").write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
                                      newline="\n")
    print(f"Records: {len(records)}; distributions: {summary['distributions']}; data services: {summary['services']}; "
          f"catalogue score: {summary['catalogue_score']:.2f}")
    for path in (records_path, distributions_path, out / "summary.md", out / "summary.json"):
        print(f"{relative(path)}: SHA-256 {sha256(path)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
