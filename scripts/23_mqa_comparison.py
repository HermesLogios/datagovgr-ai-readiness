r"""
23_mqa_comparison.py
Phase 3, Metadata Quality Assessment (MQA): comparison of the scores of this project (21_mqa.py on the snapshot of
2026-10-24, frozen with SHA-256 on 2026-11-29 before any value of data.europa.eu was read, with the three corrections
of 2026-11-30 that this comparison found, the export of the portal proved and the reviewer approved) with the values
that data.europa.eu holds for the same records (22_mqa_official.py), as the reviewer approved on 2026-11-29: the
records of 24/10 that have a measurement of data.europa.eu, next to the totals of the MQA report of the catalogue.

What it does, in order:
  1. Matches every dataset of data.europa.eu with a record of the snapshot: the end of its address or its identifier
     equal to the identifier (id) of a record; otherwise equal to exactly one other key of a record (name, identifier
     or guid of a harvest); otherwise one landing page shared with exactly one record. When two datasets of
     data.europa.eu match one record, the one with a measurement of the current methodology and the latest date wins.
  2. For the pairs with a measurement of the current methodology (finalScore), compares the 18 indicators of the
     dataset, the score of the dataset and the final score. data.europa.eu holds no measurement of distributions; for
     a record without embedded data services the mean score of its distributions at data.europa.eu follows from
     2 x final score - score of the dataset.
  3. Gives every difference of the final score of at least 0.01 one cause, in this order:
       - changed after 24/10: the score of this project on the snapshot of 2026-11-25 equals the value of
         data.europa.eu (within 0.01);
       - access-service addresses written alone (rule 4 of 2026-11-29): the record has such an address;
       - indicators of the dataset: the score of the dataset differs;
       - endpoint tests of the described data services (correction of 2026-11-30): the record has data services
         that the export describes, whose endpoint test has no check here; the difference equals the endpoint tests
         that pass at data.europa.eu, alone or with accessibility tests of the distributions;
       - accessibility tests: the difference of the distributions can come from the two tests that depend on a
         request (HTTP 2xx), the only indicators of a distribution that do not follow from the metadata; the basis of
         the tests of this project names the kind (no check, link checker of the portal, page of the dataset);
       - invalid addresses (rule 7 of 2026-11-29): the record has invalid addresses, which score 0 here with their
         tests, and data.europa.eu scores higher by no more than these addresses and their tests can add;
       - other.
  4. Compares the coverage of every indicator with the MQA report of the catalogue (xlsx of 2026-11-29).
  5. Writes data/processed/mqa_comparison_2026-10-24.csv (one row per record of the snapshot) and
     outputs/mqa_comparison_2026-10-24/summary.md.

Usage (from the project root, with the .venv activated):
    python scripts\23_mqa_comparison.py

Only files of the repository are read; no request is sent.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aiready import mqa  # noqa: E402

PROCESSED_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
DATE = "2026-10-24"
OURS_FILE = PROCESSED_DIR / f"mqa_records_{DATE}.csv"
DISTRIBUTIONS_FILE = PROCESSED_DIR / f"mqa_distributions_{DATE}.csv.gz"
SUMMARY_FILE = OUT_DIR / f"mqa_{DATE}" / "summary.json"
OFFICIAL_DIR = ROOT / "data" / "raw" / "mqa_official_2026-11-29"
SNAPSHOT = ROOT / "data" / "raw" / f"catalog_{DATE}.jsonl.gz"
LATER_SNAPSHOT = ROOT / "data" / "raw" / "catalog_2026-11-25.jsonl.gz"
SAMPLE_FILE = PROCESSED_DIR / "sample.csv"
ASSESSMENT_FILE = PROCESSED_DIR / f"assessment_{DATE}.csv"
DATASET_BASE = "http://data.europa.eu/88u/dataset/"
EU_PAGE = "https://data.europa.eu/data/datasets/{}?locale=el"
PORTAL_PAGE = "https://data.gov.gr/dataset/"
TOLERANCE = 0.01

METRICS = {
    "title": "titleAvailability", "description": "descriptionAvailability", "keyword": "keywordAvailability",
    "theme": "categoryAvailability", "spatial": "spatialAvailability", "temporal": "temporalAvailability",
    "modified": "dateModifiedAvailability", "issued": "dateIssuedAvailability", "relation": "relationAvailability",
    "legislation": "applicableLegislationAvailability", "identifier": "dctIdentifierAvailability",
    "landing_page": "landingPageAvailability", "adms_identifier": "admsIdentifierAvailability",
    "publisher": "publisherAvailability", "contact_point": "contactPointAvailability",
    "access_rights_vocabulary": "accessRightsVocabularyAlignment", "access_rights": "accessRightsAvailability",
    "provenance": "provenanceAvailability",
}
REPORT_LABELS = {
    "dataset": {"admsidentifier": "adms_identifier", "dctidentifier": "identifier", "landingpage": "landing_page",
                "applicablelegislation": "legislation", "categories": "theme", "dateofissue": "issued",
                "description": "description", "geosearch": "spatial", "keywordusage": "keyword",
                "modificationdate": "modified", "relatedresource": "relation", "timebasedsearch": "temporal",
                "title": "title", "accessrightsvocabulary": "access_rights_vocabulary",
                "accessrestrictions": "access_rights", "contactpoint": "contact_point", "provenance": "provenance",
                "publisher": "publisher"},
    "distribution": {"accessurlaccessibilitytest": "access_url_test", "accessurlavailable": "access_url",
                     "downloadurlaccessibilitytest": "download_url_test", "downloadurlavailable": "download_url",
                     "filesize": "byte_size", "format": "format", "mediatype": "media_type", "dateofissue": "issued",
                     "description": "description", "modificationdate": "modified", "title": "title",
                     "formatfromvocabulary": "format_vocabulary", "machineinterpretable": "machine_readable",
                     "mediatypefromvocabulary": "media_type_vocabulary", "nonproprietary": "non_proprietary",
                     "documentation": "documentation", "knownlicence": "license_vocabulary",
                     "licenseinformation": "license", "rights": "rights", "status": "status"},
    "data service": {"endpointurl": "endpoint_url", "endpointurlstatuscode": "endpoint_url_test", "format": "format",
                     "landingpage": "landing_page", "landingpagestatuscode": "landing_page_test", "categories": "theme",
                     "keywordusage": "keyword", "title": "title", "conformsto": "conforms_to",
                     "endpointdescription": "endpoint_description", "formatfromvocabulary": "format_vocabulary",
                     "servesdataset": "serves_dataset", "accessrestrictions": "access_rights",
                     "description": "description", "documentation": "documentation", "knownlicence": "license_vocabulary",
                     "licenseinformation": "license", "publisher": "publisher"},
}
CAUSE_SAME = "same score"
CAUSE_LATER = "changed after 24/10"
CAUSE_ADDRESSES = "access-service addresses written alone"
CAUSE_DATASET = "indicators of the dataset"
CAUSE_ENDPOINTS = "endpoint tests of the described data services: not checked here, passed at data.europa.eu"
CAUSE_ENDPOINTS_TESTS = "endpoint tests of the described data services and accessibility tests"
CAUSE_TESTS_FAILED = "accessibility tests: passed at data.europa.eu, failed or not checked here"
CAUSE_TESTS_PASSED = "accessibility tests: passed here, failed at data.europa.eu"
CAUSE_INVALID = "invalid addresses: scored 0 here, counted at data.europa.eu"
CAUSE_OTHER = "other"
CAUSES = (CAUSE_SAME, CAUSE_LATER, CAUSE_ADDRESSES, CAUSE_DATASET, CAUSE_ENDPOINTS, CAUSE_ENDPOINTS_TESTS,
          CAUSE_TESTS_FAILED, CAUSE_TESTS_PASSED, CAUSE_INVALID, CAUSE_OTHER)
COLUMNS = ["id", "name", "kind", "title", "eu_dataset", "match", "eu_method", "eu_generated", "dataset_score",
           "eu_dataset_score", "final", "eu_final", "difference", "differing_indicators", "distributions",
           "distribution_mean", "eu_distribution_mean", "services", "address_services", "described_services",
           "later_final", "access_test_bases", "download_test_bases", "cause"]


def read_table(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def read_official(folder: Path) -> tuple[list[dict], dict]:
    """Datasets of data.europa.eu and their measurements: address -> metric -> (value, generated)."""
    datasets = read_table(folder / "datasets.csv")
    measurements = defaultdict(dict)
    with gzip.open(folder / "measurements.csv.gz", "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            measurements[row["dataset"]][row["metric"]] = (row["value"], row["generated"])
    return datasets, measurements


def suffix(address: str) -> str:
    return address[len(DATASET_BASE):] if address.startswith(DATASET_BASE) else address


def match(ours: list[dict], datasets: list[dict], measurements: dict) -> tuple[dict, Counter]:
    """Record id -> (address at data.europa.eu, method); and the count of every method over the datasets of data.europa.eu."""
    by_id = {row["id"]: row for row in ours}
    by_key = defaultdict(list)
    by_landing = defaultdict(list)
    for row in ours:
        for key in row["match_keys"].split("|")[1:]:
            by_key[key].append(row)
        for page in row["landing_pages"].split("|"):
            if page:
                by_landing[page.rstrip("/")].append(row)
    found, methods = {}, Counter()
    for item in datasets:
        candidates = [suffix(item["dataset"])] + [value for value in item["identifiers"].split("|") if value]
        record, method = None, "none"
        for value in candidates:
            if value in by_id:
                record, method = by_id[value], "id"
                break
        if record is None:
            for value in candidates:
                if len({id(row) for row in by_key.get(value, [])}) == 1:
                    record, method = by_key[value][0], "other key"
                    break
        if record is None:
            pages = [page.rstrip("/") for page in item["landing_pages"].split("|") if page]
            rows = {row["id"]: row for page in pages for row in by_landing.get(page, [])}
            if len(rows) == 1:
                record, method = next(iter(rows.values())), "landing page"
            elif len(rows) > 1:
                method = "landing page of several records"
        methods[method] += 1
        if record is not None:
            current = found.get(record["id"])
            if current is None or rank(item["dataset"], measurements) > rank(current[0], measurements):
                found[record["id"]] = (item["dataset"], method)
    return found, methods


def rank(address: str, measurements: dict) -> tuple:
    metrics = measurements.get(address, {})
    return ("finalScore" in metrics, metrics.get("finalScore", ("", ""))[1])


def bases_by_record(path: Path, owners: dict) -> dict:
    """Record id -> counts of the results of the two tests of its distributions, by basis and outcome."""
    counts = defaultdict(lambda: {"access": Counter(), "download": Counter()})
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            record = owners.get(row["resource_id"], row["name"])
            for test, column, flag in (("access", "access_url_test_basis", "dist_access_url_test"),
                                       ("download", "download_url_test_basis", "dist_download_url_test")):
                outcome = "passed" if row[flag] == "1" else "failed"
                counts[record][test][(row[column], outcome)] += 1
    return counts


def describe_bases(counter: Counter) -> str:
    return "; ".join(f"{basis} {outcome} {count}" for (basis, outcome), count in sorted(counter.items()))


def tests_cause(gap: float, distributions: int, bases: dict) -> str | None:
    """Cause of a difference of the distributions that the two accessibility tests can explain, or None.

    A test can turn the other way at data.europa.eu only when an address exists and is valid here: a test failed here
    with no check or by the link checker of the portal may pass there; a test passed here as the page of the dataset or
    by the link checker may fail there.
    """
    if distributions == 0:
        return None
    tests = list(bases["access"].items()) + list(bases["download"].items())
    failed = sum(count for (basis, outcome), count in tests
                 if outcome == "failed" and basis in (mqa.BASIS_NO_CHECK, mqa.BASIS_CHECKER))
    passed = sum(count for (basis, outcome), count in tests
                 if outcome == "passed" and basis in (mqa.BASIS_PORTAL_PAGE, mqa.BASIS_CHECKER))
    units = gap / (0.25 / distributions)
    if abs(units - round(units)) > 0.05 or round(units) == 0:
        return None
    if units > 0 and round(units) <= failed:
        return CAUSE_TESTS_FAILED
    if units < 0 and -round(units) <= passed:
        return CAUSE_TESTS_PASSED
    return None


def invalid_cause(sum_gap: float, bases: dict) -> str | None:
    """Cause of a difference of the sum of the scores of the distributions that invalid addresses can explain, or
    None. An invalid address scores 0 here, with its test (rule 7); counted at data.europa.eu, an invalid access
    address can add at most 1.25 (the address and its test) and an invalid download address at most 0.5."""
    access = sum(count for (basis, outcome), count in bases["access"].items() if basis == mqa.BASIS_INVALID)
    download = sum(count for (basis, outcome), count in bases["download"].items() if basis == mqa.BASIS_INVALID)
    units = sum_gap / 0.25
    if not (access or download) or abs(units - round(units)) > 0.05:
        return None
    return CAUSE_INVALID if 0 < round(units) <= 5 * access + 2 * download else None


def described_cause(difference: float, distributions: int, described: int, bases: dict) -> str:
    """Cause of a difference of a record whose data services are all described by the export.

    The endpoint test of such a data service has no check here and scores 0; at data.europa.eu it passes when the
    endpoint answers, which adds 0.25 / (number of data services) to the mean of the data services for each endpoint
    that passes. The final score is the mean of three groups (two without distributions), so the difference of the
    sum of the groups is the difference of the final score times the number of groups. The cause is the endpoint
    tests when that sum equals a number of passing endpoints, and the endpoint tests with the accessibility tests of
    the distributions when the rest is a difference that the tests can explain.
    """
    groups = 2 + (1 if distributions else 0)
    total = difference * groups
    steps = [0.25 * passing / described for passing in range(described + 1)]
    for passing in range(described, 0, -1):
        if abs(total - steps[passing]) < 0.005:
            return CAUSE_ENDPOINTS
    for passing in range(described, -1, -1):
        found = tests_cause(total - steps[passing], distributions, bases)
        if found:
            return CAUSE_ENDPOINTS_TESTS if passing else found
    for passing in range(described, -1, -1):
        if distributions and invalid_cause((total - steps[passing]) * distributions, bases):
            return CAUSE_INVALID
    return CAUSE_OTHER


def later_scores(path: Path, reference: mqa.Reference) -> dict:
    """Scores of the records of a later snapshot, with the data services of the portal of the same snapshot."""
    if not path.is_file():
        return {}
    records = mqa.read_records(path)
    return {str(record.get("id")): result for record, result in zip(records, mqa.assess_catalogue(records, reference))}


def number(value, digits: int = 4) -> str:
    return "" if value is None or value == "" else f"{float(value):.{digits}f}"


def compare_record(row: dict, pair, measurements: dict, later: dict, bases: dict) -> dict:
    out = {key: row.get(key, "") for key in ("id", "name", "kind", "title", "dataset_score", "final", "distributions",
                                               "distribution_mean", "services", "address_services",
                                               "described_services")}
    out.update({"eu_dataset": "", "match": "none", "eu_method": "", "eu_generated": "", "eu_dataset_score": "",
                "eu_final": "", "difference": "", "differing_indicators": "", "eu_distribution_mean": "",
                "later_final": number(later[row["id"]].final) if row["id"] in later else "",
                "access_test_bases": describe_bases(bases[row["id"]]["access"]),
                "download_test_bases": describe_bases(bases[row["id"]]["download"]), "cause": ""})
    if pair is None:
        return out
    address, method = pair
    metrics = measurements.get(address, {})
    out.update({"eu_dataset": address, "match": method})
    if "finalScore" not in metrics:
        out["eu_method"] = "previous methodology" if metrics else "no measurement"
        return out
    eu_final = float(metrics["finalScore"][0])
    eu_dataset = float(metrics["scoring"][0])
    differing = [key for key, metric in METRICS.items()
                 if metric in metrics and (metrics[metric][0] == "true") != (row["ds_" + key] == "1")]
    difference = eu_final - float(row["final"])
    distributions = int(row["distributions"])
    eu_distribution = 2 * eu_final - eu_dataset if distributions and int(row["services"]) == 0 else None
    out.update({"eu_method": "current methodology", "eu_generated": metrics["finalScore"][1],
                "eu_dataset_score": number(eu_dataset), "eu_final": number(eu_final), "difference": number(difference),
                "differing_indicators": ";".join(differing), "eu_distribution_mean": number(eu_distribution)})
    if abs(difference) < TOLERANCE:
        cause = CAUSE_SAME
    elif row["id"] in later and abs(later[row["id"]].final - eu_final) < TOLERANCE:
        cause = CAUSE_LATER
    elif int(row.get("address_services") or 0) > 0:
        cause = CAUSE_ADDRESSES
    elif abs(eu_dataset - float(row["dataset_score"])) >= TOLERANCE:
        cause = CAUSE_DATASET
    elif int(row.get("described_services") or 0) > 0:
        cause = described_cause(difference, distributions, int(row["described_services"]), bases[row["id"]])
    else:
        gap = (eu_distribution - float(row["distribution_mean"])) if eu_distribution is not None else 0.0
        cause = (tests_cause(gap, distributions, bases[row["id"]])
                 or invalid_cause(gap * distributions, bases[row["id"]]) or CAUSE_OTHER)
    out["cause"] = cause
    return out


def normalise(label: str) -> str:
    return re.sub(r"[^a-z0-9]", "", label.lower())


def read_report(path: Path) -> dict:
    """Totals and coverage of the MQA report of the catalogue (xlsx of data.europa.eu)."""
    from openpyxl import load_workbook
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = [list(cells) for cells in workbook.worksheets[0].iter_rows(values_only=True)]
    finally:
        workbook.close()   # a workbook opened for reading only keeps its file open until it is closed
    report = {"totals": {}, "coverage": {"dataset": {}, "distribution": {}, "data service": {}}}
    section = None
    for cells in rows:
        values = [cell for cell in cells if cell is not None]
        if not values:
            continue
        first = str(values[0])
        if first == "Rating" and len(values) > 1:
            report["totals"]["rating"] = float(values[1])
        elif first == "Datasets":
            labels = values[0::2]
            report["totals"].update({str(label): float(value) for label, value in zip(labels, values[1::2])})
        elif first in ("Dataset metrics", "Distribution metrics", "Data service metrics"):
            section = {"Dataset metrics": "dataset", "Distribution metrics": "distribution",
                       "Data service metrics": "data service"}[first]
        elif section and len(values) == 3 and first != "Indicator":
            key = REPORT_LABELS[section].get(normalise(first))
            if key:
                coverage = values[2]
                report["coverage"][section][key] = float(coverage) if isinstance(coverage, (int, float)) else None
    return report


def share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "-"


def md(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def build_summary(rows: list[dict], methods: Counter, ours_total: int, report: dict, ours_summary: dict,
                  sample: list[dict]) -> str:
    pairs = [row for row in rows if row["eu_method"] == "current methodology"]
    previous = sum(1 for row in rows if row["eu_method"] == "previous methodology")
    unmeasured = sum(1 for row in rows if row["eu_method"] == "no measurement")
    unmatched = sum(1 for row in rows if row["match"] == "none")
    lines = [
        f"# MQA: this project and data.europa.eu, snapshot of {DATE}",
        "",
        "The scores of this project (`21_mqa.py`) were frozen with SHA-256 on 2026-11-29 before any value of "
        "data.europa.eu was read (project log); the three corrections of 2026-11-30, found by this comparison, were "
        "proved on the export of the portal and approved by the reviewer (`criteria/mqa_mapping.md`). The values of "
        "data.europa.eu come from its "
        "public SPARQL endpoint "
        "(`22_mqa_official.py`, `data/raw/mqa_official_2026-11-29`); data.europa.eu holds for every dataset the 18 "
        "indicators of the dataset, its score and its final score, and no measurement of distributions.",
        "",
        "## Matching",
        "",
        "| Datasets of data.europa.eu matched by | Datasets |",
        "| --- | --- |",
    ]
    for method in ("id", "other key", "landing page", "landing page of several records", "none"):
        lines.append(f"| {method} | {methods.get(method, 0):,} |")
    lines += ["", "| Records of the snapshot | Records |", "| --- | --- |",
              f"| In the snapshot | {ours_total:,} |",
              f"| Matched, with a measurement of the current methodology | {len(pairs):,} |",
              f"| Matched, with measurements of the previous methodology only | {previous:,} |",
              f"| Matched, without a measurement | {unmeasured:,} |",
              f"| Not found at data.europa.eu | {unmatched:,} |",
              "", "| Month of the final score of data.europa.eu | Records |", "| --- | --- |"]
    for month, count in sorted(Counter(row["eu_generated"][:7] for row in pairs).items()):
        lines.append(f"| {month} | {count:,} |")
    lines += ["", "## Indicators of the dataset", "",
              "| Indicator | Both met | Both not met | Met here only | Met at data.europa.eu only |",
              "| --- | --- | --- | --- | --- |"]
    labels = {item.key: item.label for item in mqa.DATASET_INDICATORS}
    for key in METRICS:
        here_only = sum(1 for row in pairs if key in row["differing_indicators"].split(";") and row["_ours"][key])
        eu_only = sum(1 for row in pairs if key in row["differing_indicators"].split(";") and not row["_ours"][key])
        both = sum(1 for row in pairs if row["_ours"][key] and key not in row["differing_indicators"].split(";"))
        neither = len(pairs) - both - here_only - eu_only
        lines.append(f"| {labels[key]} | {both:,} | {neither:,} | {here_only:,} | {eu_only:,} |")
    same_dataset = sum(1 for row in pairs if abs(float(row["eu_dataset_score"]) - float(row["dataset_score"])) < TOLERANCE)
    differences = [float(row["difference"]) for row in pairs]
    lines += ["", "## Scores", "", "| What | Value |", "| --- | --- |",
              f"| Same score of the dataset (within {TOLERANCE}) | {same_dataset:,} of {len(pairs):,} "
              f"({share(same_dataset, len(pairs))}) |",
              f"| Mean final score here / at data.europa.eu | {statistics.mean(float(r['final']) for r in pairs):.2f} / "
              f"{statistics.mean(float(r['eu_final']) for r in pairs):.2f} |",
              f"| Same final score (within {TOLERANCE}) | {sum(1 for d in differences if abs(d) < TOLERANCE):,} "
              f"({share(sum(1 for d in differences if abs(d) < TOLERANCE), len(pairs))}) |",
              f"| Mean difference, data.europa.eu minus this project | {statistics.mean(differences):+.3f} |",
              "", "| Difference of the final score (rounded to 0.25) | Records |", "| --- | --- |"]
    for value, count in sorted(Counter(round(d * 4) / 4 for d in differences).items()):
        lines.append(f"| {value:+.2f} | {count:,} |")
    lines += ["", "## Causes of the differences of the final score", "",
              "| Cause | Records | Mean difference |", "| --- | --- | --- |"]
    for cause in CAUSES:
        selected = [float(row["difference"]) for row in pairs if row["cause"] == cause]
        if selected:
            lines.append(f"| {cause} | {len(selected):,} | {statistics.mean(selected):+.3f} |")
    lines += ["", "## Coverage of the indicators: MQA report of data.europa.eu and this project", "",
              f"The report of 2026-11-29 rates the catalogue {report['totals'].get('rating', 0):.2f} over "
              f"{report['totals'].get('Datasets', 0):,.0f} datasets, {report['totals'].get('Distributions', 0):,.0f} "
              f"distributions and {report['totals'].get('Data service metrics', 0):,.0f} data services; this project "
              f"rates the {ours_summary['records'] - ours_summary['excluded']:,} records of the snapshot "
              f"{ours_summary['catalogue_score']:.2f}. The two sets of datasets differ, so the coverages are shown side "
              "by side, not as a test.", ""]
    for section, title in (("dataset", "Dataset"), ("distribution", "Distribution"), ("data service", "Data service")):
        lines += [f"### {title}", "", "| Indicator | Report | This project |", "| --- | --- | --- |"]
        coverage = ours_summary["coverage"][section]
        for key, values in coverage.items():
            reported = report["coverage"][section].get(key)
            lines.append(f"| {values['label']} | {'-' if reported is None else f'{reported:.1f}%'} | "
                         f"{share(values['met'], values['total'])} |")
        lines.append("")
    lines += ["## The 36 datasets of the sample", "",
              "| Sample | Dataset | Here | data.europa.eu | Difference | Cause | Indicators that differ |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in sample:
        eu_link = f"[{row['eu_final']}]({EU_PAGE.format(suffix(row['eu_dataset']))})" if row["eu_final"] else "-"
        lines.append(f"| {row['sample_id']} | [{md(row['title'])}]({PORTAL_PAGE}{row['name']}) | {row['final']} | {eu_link} | "
                     f"{row['difference'] or '-'} | {row['cause'] or row['eu_method'] or 'not found'} | "
                     f"{row['differing_indicators'] or '-'} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Comparison of the MQA scores with data.europa.eu.")
    parser.add_argument("--official", type=Path, default=OFFICIAL_DIR, help="folder written by 22_mqa_official.py")
    parser.add_argument("--later", type=Path, default=LATER_SNAPSHOT, help="later snapshot for the cause 'changed'")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ours = read_table(OURS_FILE)
    datasets, measurements = read_official(args.official)
    found, methods = match(ours, datasets, measurements)
    reference = mqa.load_reference()
    later = later_scores(args.later, reference)
    owners = {str(resource.get("id")): str(record.get("id")) for record in mqa.read_records(SNAPSHOT)
              for resource in record.get("resources") or [] if isinstance(resource, dict)}
    bases = bases_by_record(DISTRIBUTIONS_FILE, owners)
    rows = []
    for row in ours:
        compared = compare_record(row, found.get(row["id"]), measurements, later, bases)
        compared["_ours"] = {key: row["ds_" + key] == "1" for key in METRICS}
        rows.append(compared)
    report = read_report(args.official / "mqa_report_data-gov-gr.xlsx")
    ours_summary = json.loads(SUMMARY_FILE.read_text(encoding="utf-8"))["summary"]
    groups = {row["sample_id"]: row["readiness_group"] for row in read_table(ASSESSMENT_FILE)}
    by_name = defaultdict(list)
    for row in rows:
        by_name[row["name"]].append(row)
    sample = []
    for item in read_table(SAMPLE_FILE):
        for row in by_name.get(item["name"], [])[:1]:
            sample.append({**row, "sample_id": item["sample_id"], "readiness_group": groups.get(item["sample_id"], "")})
    out_csv = PROCESSED_DIR / f"mqa_comparison_{DATE}.csv"
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    out_dir = OUT_DIR / f"mqa_comparison_{DATE}"
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = build_summary(rows, methods, len(ours), report, ours_summary, sample)
    (out_dir / "summary.md").write_text(summary, encoding="utf-8", newline="\n")
    pairs = [row for row in rows if row["eu_method"] == "current methodology"]
    print(f"Pairs with the current methodology: {len(pairs)}; same final score: "
          f"{sum(1 for row in pairs if row['cause'] == CAUSE_SAME)}")
    print(f"Causes: {dict(Counter(row['cause'] for row in pairs))}")
    print(f"Written: {out_csv.relative_to(ROOT)}, {(out_dir / 'summary.md').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
