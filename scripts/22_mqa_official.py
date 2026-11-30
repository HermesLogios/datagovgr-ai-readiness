r"""
22_mqa_official.py
Phase 3, Metadata Quality Assessment (MQA): the values that data.europa.eu holds for the datasets of the catalogue
data-gov-gr, read from its public SPARQL endpoint. The reviewer approved on 2026-11-29 the comparison with the
datasets of the snapshot of 2026-10-24 that have a measurement in that store; the values are kept apart and are read
only after the scores of this project are frozen (criteria/mqa_mapping.md).

What the store holds, as read on 2026-11-29 with queries of structure only: for every dataset, 23 measurements
(dqv:computedOn the dataset): the 18 indicators of the dataset (true or false), its score (scoring), its final score
(finalScore) and three scores of dimensions; no measurement of distributions. The address of a dataset is
http://data.europa.eu/88u/dataset/<dct:identifier written by the export of the portal>.

What it does, in order:
  1. Counts the datasets of the catalogue and lists their addresses in parts small enough for the limits of the
     endpoint (at most 10,000 rows sorted per query): a part holds the addresses that begin with the same characters
     after http://data.europa.eu/88u/dataset/, and a part with more than 9,000 addresses is split by one more
     character.
  2. For every batch of 200 datasets, reads their identifiers and landing pages, and their measurements with the
     date on which each was generated.
  3. Downloads the MQA report of the catalogue (xlsx and pdf), when the reporter of data.europa.eu answers.
  4. Writes, in data/raw/mqa_official_<date>/:
       - datasets.csv: address, identifiers and landing pages of every dataset;
       - measurements.csv.gz: dataset, metric, value, datatype and date of every measurement;
       - mqa_report_data-gov-gr.xlsx and .pdf, when downloaded;
       - manifest.json: endpoint, catalogue, time of retrieval, counts and SHA-256 of every file.
     The script prints counts only, never a value.

Usage (from the project root, with the .venv activated):
    python scripts\22_mqa_official.py

Requests go to data.europa.eu only; none to data.gov.gr. Certificates are checked through the trust store of the
operating system when the package truststore is installed (requirements.txt); otherwise through the certificates
bundled with requests.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import truststore
    truststore.inject_into_ssl()
    CERTIFICATES = "trust store of the operating system"
except ImportError:
    CERTIFICATES = "certificates bundled with requests"

import requests

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
ENDPOINT = "https://data.europa.eu/sparql"
CATALOGUE = "http://data.europa.eu/88u/catalogue/data-gov-gr"
DATASET_BASE = "http://data.europa.eu/88u/dataset/"
REPORT_URL = "https://data.europa.eu/api/mqa/reporter/report/en/{kind}?catalogueId=data-gov-gr"
USER_AGENT = "datagovgr-ai-readiness/0.1 (research project; GFOSS internship)"
PART_LIMIT = 9000
BATCH = 200
PAUSE_SECONDS = 0.5
TIMEOUT_SECONDS = 120
RETRIES = (5, 15, 45)
PREFIXES = """PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX dqv: <http://www.w3.org/ns/dqv#>
PREFIX prov: <http://www.w3.org/ns/prov#>
"""
START = len(DATASET_BASE) + 1   # position (from 1) of the first character after the base of the addresses


class QueryError(RuntimeError):
    """The endpoint did not answer a query."""


def literal(text: str) -> str:
    """A SPARQL string literal."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r") + '"'


def part_filter(prefix: str, exact: bool = False) -> str:
    """Addresses that begin with the characters, or the one address that ends with them when exact."""
    if exact:
        return f"FILTER(STR(?ds) = {literal(DATASET_BASE + prefix)})"
    return f"FILTER(SUBSTR(STR(?ds), {START}, {len(prefix)}) = {literal(prefix)})"


def count_query() -> str:
    return PREFIXES + f"SELECT (COUNT(DISTINCT ?ds) AS ?n) WHERE {{ <{CATALOGUE}> dcat:dataset ?ds }}"


def group_query(prefix: str) -> str:
    """Counts of the addresses of a part by their first len(prefix) + 1 characters."""
    condition = part_filter(prefix) if prefix else ""
    return (PREFIXES + f"SELECT ?p (COUNT(DISTINCT ?ds) AS ?n) WHERE {{ <{CATALOGUE}> dcat:dataset ?ds . {condition} "
            f"BIND(SUBSTR(STR(?ds), {START}, {len(prefix) + 1}) AS ?p) }} GROUP BY ?p")


def list_query(prefix: str, exact: bool = False) -> str:
    return (PREFIXES + f"SELECT DISTINCT ?ds WHERE {{ <{CATALOGUE}> dcat:dataset ?ds . {part_filter(prefix, exact)} }} "
            "ORDER BY ?ds")


def values(datasets: list[str]) -> str:
    return "VALUES ?ds { " + " ".join(f"<{address}>" for address in datasets) + " }"


def details_query(datasets: list[str]) -> str:
    return (PREFIXES + "SELECT ?ds ?identifier ?landing WHERE { " + values(datasets)
            + " OPTIONAL { ?ds dct:identifier ?identifier } OPTIONAL { ?ds dcat:landingPage ?landing } }")


def measurements_query(datasets: list[str]) -> str:
    return (PREFIXES + "SELECT ?ds ?metric ?value ?generated WHERE { " + values(datasets)
            + " ?m dqv:computedOn ?ds ; dqv:isMeasurementOf ?metric ; dqv:value ?value ."
            + " OPTIONAL { ?m prov:generatedAtTime ?generated } }")


def bindings(answer: dict) -> list[dict]:
    """Rows of a SPARQL JSON answer: name -> (value, datatype)."""
    rows = []
    for binding in answer.get("results", {}).get("bindings", []):
        rows.append({name: (cell.get("value", ""), cell.get("datatype", "")) for name, cell in binding.items()})
    return rows


def local_name(address: str) -> str:
    return address.rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def plan_parts(run, prefix: str = "") -> list[tuple[str, int, bool]]:
    """Parts of at most PART_LIMIT addresses, as (characters, count, exact); run sends a query and returns its rows.

    An address shorter than the characters grouped is the whole address (exact); the others begin with the characters.
    """
    parts = []
    for row in run(group_query(prefix)):
        value, count = row["p"][0], int(row["n"][0])
        exact = len(value) <= len(prefix)
        if count > PART_LIMIT and not exact:
            parts.extend(plan_parts(run, value))
        else:
            parts.append((value, count, exact))
    return parts


class Endpoint:
    """Queries to the SPARQL endpoint, with retries and a pause between requests."""

    def __init__(self, session: requests.Session):
        self.session = session
        self.queries = 0

    def run(self, query: str) -> list[dict]:
        last = None
        for wait in (0,) + RETRIES:
            if wait:
                time.sleep(wait)
            try:
                headers = {"Accept": "application/sparql-results+json"}
                response = self.session.post(ENDPOINT, data={"query": query}, timeout=TIMEOUT_SECONDS, headers=headers)
                if response.status_code == 405:
                    response = self.session.get(ENDPOINT, params={"query": query}, timeout=TIMEOUT_SECONDS,
                                                headers=headers)
                if response.status_code == 200:
                    self.queries += 1
                    time.sleep(PAUSE_SECONDS)
                    return bindings(response.json())
                last = f"HTTP {response.status_code}: {response.text[:200]}"
                if response.status_code < 500 and response.status_code != 429:
                    break
            except (requests.RequestException, ValueError) as error:
                last = str(error)
        raise QueryError(last or "no answer")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download_report(session: requests.Session, folder: Path) -> list[str]:
    saved = []
    for kind in ("xlsx", "pdf"):
        try:
            response = session.get(REPORT_URL.format(kind=kind), timeout=TIMEOUT_SECONDS)
            if response.status_code == 200 and response.content:
                path = folder / f"mqa_report_data-gov-gr.{kind}"
                path.write_bytes(response.content)
                saved.append(path.name)
            else:
                print(f"Report {kind}: HTTP {response.status_code}, not saved")
        except requests.RequestException as error:
            print(f"Report {kind}: {error}, not saved")
    return saved


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    started = datetime.now(timezone.utc)
    folder = RAW_DIR / f"mqa_official_{started.date().isoformat()}"
    folder.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    endpoint = Endpoint(session)
    print(f"Certificates: {CERTIFICATES}")
    try:
        total = int(endpoint.run(count_query())[0]["n"][0])
        parts = plan_parts(endpoint.run)
        print(f"Datasets in the catalogue: {total}; parts: {len(parts)}")
        datasets = []
        for prefix, count, exact in parts:
            listed = [row["ds"][0] for row in endpoint.run(list_query(prefix, exact))]
            if len(listed) != count:
                raise QueryError(f"part {prefix!r}: {len(listed)} addresses listed, {count} counted")
            datasets.extend(listed)
        if len(set(datasets)) != total:
            raise QueryError(f"{len(set(datasets))} distinct addresses listed, {total} counted")
        details, measurements = {}, 0
        with gzip.open(folder / "measurements.csv.gz", "wt", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["dataset", "metric", "value", "datatype", "generated"])
            for start in range(0, len(datasets), BATCH):
                batch = datasets[start:start + BATCH]
                for row in endpoint.run(details_query(batch)):
                    entry = details.setdefault(row["ds"][0], (set(), set()))
                    if row.get("identifier", ("", ""))[0]:
                        entry[0].add(row["identifier"][0])
                    if row.get("landing", ("", ""))[0]:
                        entry[1].add(row["landing"][0])
                for row in endpoint.run(measurements_query(batch)):
                    writer.writerow([row["ds"][0], local_name(row["metric"][0]), row["value"][0],
                                     local_name(row["value"][1]) if row["value"][1] else "",
                                     row.get("generated", ("", ""))[0]])
                    measurements += 1
                print(f"Datasets read: {min(start + BATCH, len(datasets))} of {len(datasets)}", end="\r")
        print()
        with open(folder / "datasets.csv", "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["dataset", "identifiers", "landing_pages"])
            for address in sorted(set(datasets)):
                identifiers, landings = details.get(address, (set(), set()))
                writer.writerow([address, "|".join(sorted(identifiers)), "|".join(sorted(landings))])
    except QueryError as error:
        print(f"Failed: {error}", file=sys.stderr)
        return 1
    reports = download_report(session, folder)
    files = ["datasets.csv", "measurements.csv.gz"] + reports
    manifest = {
        "endpoint": ENDPOINT,
        "catalogue": CATALOGUE,
        "retrieved": started.isoformat(timespec="seconds"),
        "datasets": len(set(datasets)),
        "measurements": measurements,
        "queries": endpoint.queries,
        "files": {name: sha256(folder / name) for name in files},
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Datasets: {manifest['datasets']}; measurements: {measurements}; queries: {endpoint.queries}")
    for name, digest in manifest["files"].items():
        print(f"{name}: SHA-256 {digest}")
    print(f"Written in {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
