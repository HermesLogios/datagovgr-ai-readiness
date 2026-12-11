r"""
24_removed_datasets.py
The datasets removed from the catalogue between the two snapshots, what kind of datasets they were, and the likely
reason for the removal of each (rules approved by the reviewer on 4 December 2026).

A dataset is removed when its identifier, present in the first snapshot, is held by no record of the second snapshot,
of any type (DECISIONS.md #63).

What it does, in order:
  1. Reads the two snapshots of the catalogue (data/raw/catalog_2026-10-24.jsonl.gz and catalog_2026-11-25.jsonl.gz)
     and finds the removed datasets.
  2. Describes every removed dataset from the metadata of the first snapshot only: title, organisation, page address,
     themes and keywords, origin (migrated from the previous portal: keyword "Από μετάπτωση"; harvested from a
     source: extra field harvest_source_title; otherwise published on the portal), dates of creation and of the last
     change, resources (number, formats, uploaded on the portal or linked, result of the link checker of the portal),
     the scores of the study on the first snapshot (data/processed/metadata_checks_<first date>.csv and
     mqa_records_<first date>.csv) and the views. The bundle of the portal (the ZIP of all the files) is left out of
     the resources, as in 04_metadata_checks.py.
  3. Looks for traces of every removed dataset on the second snapshot:
       a. a new record, of any type, with the same title and the same organisation (titles and names of organisations
          compared without accents, case or extra spaces);
       b. another record with the same page name (in CKAN a name belongs to one record at a time, as the name column
          of the package table is unique: ckan/model/package.py);
       c. another record of the same organisation that holds the address (url) of a resource of the dataset, told
          apart by whether that record is new or was already on the first snapshot; records of other organisations
          that hold such an address are listed, but do not count as a trace;
       d. a dataset of the first snapshot with the same title and organisation that is still in the second;
       e. how many datasets the same organisation, and the same harvest source, lost between the snapshots.
     For the traces, a renamed organisation counts as the same organisation as its new name (SUCCESSORS). The new
     records of the organisation between the snapshots are listed for the review, which judges whether one of them
     replaced the dataset (for example a decision record, or a dataset that gathers several into one).
  4. With --check-portal, asks the portal about every removed dataset (action package_show, one request per second)
     and stores every answer as it comes in data/raw/removed_status_<date>.json. Without it, the newest stored check
     is read, if there is one. CKAN 2.11.3, the version of the portal (manifests of the snapshots), answers a request
     without a login:
       - with the dataset (HTTP 200) when it is active and public;
       - with an "Authorization Error" (HTTP 403) when the dataset is still in the database but is not public: deleted
         (package_delete only marks it as deleted) or private;
       - with a "Not Found Error" (HTTP 404) when no dataset has the identifier: it was purged (dataset_purge), or it
         never existed.
     Sources in the code of CKAN 2.11.3: ckan/logic/action/get.py (package_show), ckan/logic/auth/get.py
     (package_show), ckan/lib/plugins.py (DefaultPermissionLabels), ckan/model/package.py (Package.get),
     ckan/logic/action/delete.py (package_delete, dataset_purge) and ckan/views/api.py (errors and HTTP codes).
     Any other answer is recorded as no usable answer.
  5. Proposes a reason for every removed dataset, the first of these that applies:
       1. back on the portal: the check found the dataset active and public;
       2. published again under a new identifier: trace a or b, or trace c with a new record;
       3. duplicate removed: trace d, or trace c with a record that was already on the first snapshot;
       4. left the harvest source: a harvested dataset without trace a to d;
       5. cleared by the organisation: no trace a to d, and the organisation lost at least 3 datasets;
       6. withdrawn alone, without evidence.
     Reasons 1 to 3 rest on evidence; reasons 4 to 6 are conjectures.
  6. Writes:
       - data/processed/removed_datasets_<second date>.csv, one row per removed dataset;
       - outputs/removed_<second date>/summary.md.

The reasons are proposals; they become final after the review recorded in DECISIONS.md.

Usage (from the project root, with the .venv activated):
    python scripts\24_removed_datasets.py                  from the snapshots and the newest stored check, if any
    python scripts\24_removed_datasets.py --check-portal   asks the portal first (about one minute)

Without --check-portal no request is sent to the portal or to any other site. With it, only the action package_show
of the portal is called, which reads and never modifies anything.

Certificates of the portal are checked through the trust store of the operating system when the package truststore
is installed (requirements.txt); otherwise through the certificates bundled with requests.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import importlib.util
import json
import os
import platform
import statistics
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    import truststore
    truststore.inject_into_ssl()
    CERTIFICATES = "trust store of the operating system"
except ImportError:
    CERTIFICATES = "certificates bundled with requests"

import requests

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
METADATA_CHECKS = ROOT / "scripts" / "04_metadata_checks.py"
FIRST_SNAPSHOT = RAW_DIR / "catalog_2026-10-24.jsonl.gz"
SECOND_SNAPSHOT = RAW_DIR / "catalog_2026-11-25.jsonl.gz"

PORTAL = "https://data.gov.gr"                     # address of the pages of the records
BASE_URL = os.environ.get("DATAGOVGR_BASE_URL", PORTAL).rstrip("/")
API_URL = BASE_URL + "/api/3/action/"
HEADERS = {"User-Agent": "datagovgr-ai-readiness/0.1 (research project; GFOSS internship)"}
PAUSE_SECONDS = 1.0           # pause before the request of every dataset, to keep the load low
TIMEOUT_SECONDS = 60          # maximum wait for one answer
MAX_ATTEMPTS = 4              # attempts per dataset on a network error, HTTP 429 or 5xx
RETRY_WAIT_SECONDS = 10       # wait before the next attempt: this, times the number of the attempt
PROGRESS_EVERY = 10           # a line on the console every so many datasets

MIGRATION_KEYWORD = "Από μετάπτωση"      # keyword of the datasets migrated from the previous portal (04_metadata_checks.py)
HARVEST_SOURCE = "harvest_source_title"  # extra field of a harvested dataset: the title of its harvest source
SUCCESSORS = {   # old name: new name of a renamed organisation, the same organisation for the traces
    # Ministry of Finance, renamed Ministry of National Economy and Finance: Presidential Decree 77/2023,
    # Government Gazette A' 130/27-06-2023, article 1
    "ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ": "Υπουργείο Εθνικής Οικονομίας και Οικονομικών",
}
ORGANISATION_CLEARING = 3                # reason 5: datasets of one organisation removed between the snapshots
SCORE_COLUMNS = ["m1_score", "m2_score", "m3_score", "m4_score", "m6_score", "m7_score", "m9_score", "q5_score",
                 "q6_score"]

# Readings of the answer of package_show (CKAN 2.11.3), and their short form for the evidence of a reason
ACTIVE = "active and public"
NOT_PUBLIC = "not public (deleted or private)"
NOT_FOUND = "not found (purged, or never created)"
NO_ANSWER = "no usable answer"
NOT_CHECKED = "not checked"
SHORT_STATES = {ACTIVE: "active and public", NOT_PUBLIC: "not public", NOT_FOUND: "not found",
                NO_ANSWER: "no usable answer"}
STATE_ROWS = [("200", ACTIVE), ("403", NOT_PUBLIC), ("404", NOT_FOUND), ("other or none", NO_ANSWER),
              ("-", NOT_CHECKED)]

REASONS = {   # number: (reason, basis)
    1: ("back on the portal", "evidence"),
    2: ("published again under a new identifier", "evidence"),
    3: ("duplicate removed", "evidence"),
    4: ("left the harvest source", "conjecture"),
    5: ("cleared by the organisation", "conjecture"),
    6: ("withdrawn alone, without evidence", "conjecture"),
}
TRACE_ROWS = [
    ("trace_a", "a. a new record with the same title and organisation"),
    ("trace_b", "b. another record with the same page name"),
    ("trace_c_new", "c. a new record of the same organisation with the address of a resource"),
    ("trace_c_existing", "c. a record of the same organisation, already on the first snapshot, with the address of a "
                         "resource"),
    ("trace_d", "d. a dataset with the same title and organisation on the first snapshot, still on the portal"),
]
ORIGINS = [("migrated", "migrated from the previous portal"), ("harvested", "harvested from a source"),
           ("published", "published on the portal")]

COLUMNS = [
    "id", "name", "title", "organisation", "address", "themes", "keywords", "origin", "harvest_source", "created",
    "modified", "resources", "formats", "on_portal", "linked", "link_checked", "link_broken", "views_total",
    "views_recent", "mqa_final", "mqa_band", *SCORE_COLUMNS, "trace_a", "trace_b", "trace_c_new", "trace_c_existing",
    "trace_c_other_organisations", "trace_d", "removed_same_organisation", "removed_same_source",
    "organisation_first", "organisation_second", "organisation_new_records", "organisation_new_types",
    "new_records_for_review", "portal_status", "portal_http_status", "portal_checked_utc", "reason_number", "reason", "basis", "evidence",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def read_table(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"File not found: {relative(path)}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path: Path, rows: list[dict], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_metadata_checks():
    """The script of the metadata checks as a module, for its reading of the resources and of their addresses."""
    spec = importlib.util.spec_from_file_location("metadata_checks", METADATA_CHECKS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fmt_int(number) -> str:
    return f"{int(number):,}"


def fmt_share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def normalised_title(text) -> str:
    """A title or a name of an organisation for comparison: without accents, in lower case, with single spaces."""
    decomposed = unicodedata.normalize("NFKD", str(text or ""))
    plain = "".join(character for character in decomposed if not unicodedata.combining(character))
    return " ".join(plain.casefold().split())


SUCCESSOR_KEYS = {normalised_title(old): normalised_title(new) for old, new in SUCCESSORS.items()}


def read_records(path: Path) -> list[dict]:
    """Every record of a snapshot (datasets, data services and decisions), as the API returned it."""
    if not path.exists():
        raise SystemExit(f"Snapshot not found: {relative(path)}")
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def kind_of(record: dict) -> str:
    return record.get("type") or "dataset"


def organisation_of(record: dict) -> str:
    return str((record.get("organization") or {}).get("title") or "").strip()


def organisation_key(record: dict) -> str:
    return normalised_title(organisation_of(record))


def publisher_key(record: dict) -> str:
    """The organisation of a record for the traces: a renamed organisation counts as its new name."""
    key = organisation_key(record)
    return SUCCESSOR_KEYS.get(key, key)


def title_key(record: dict) -> tuple[str, str]:
    return publisher_key(record), normalised_title(record.get("title"))


def page_path(record: dict) -> str:
    """The path of the page of a record on the portal: <type>/<name>, as dataset/..., decision/... or data-service/..."""
    return f"{kind_of(record)}/{record.get('name') or record.get('id')}"


def page_address(path: str) -> str:
    return f"{PORTAL}/{path}" if path else ""


def extra_value(record: dict, key: str) -> str:
    for item in record.get("extras") or []:
        if isinstance(item, dict) and item.get("key") == key:
            return str(item.get("value") or "").strip()
    return ""


def tag_names(record: dict) -> list[str]:
    names = [str(tag.get("display_name") or tag.get("name") or "").strip()
             for tag in record.get("tags") or [] if isinstance(tag, dict)]
    return [name for name in names if name]


def as_list(value) -> list:
    if value is None or value == "":
        return []
    return value if isinstance(value, list) else [value]


def origin_of(dataset: dict) -> tuple[str, str]:
    """The origin of a dataset: harvested (with the title of its source), migrated from the previous portal, or
    published on the portal."""
    source = extra_value(dataset, HARVEST_SOURCE)
    if source:
        return "harvested", source
    names = {str(tag.get("name") or "").strip() for tag in dataset.get("tags") or [] if isinstance(tag, dict)}
    if MIGRATION_KEYWORD in names:
        return "migrated", ""
    return "published", ""


def resource_facts(module, dataset: dict) -> dict:
    """The resources of a dataset: how many, in which formats, uploaded on the portal (or in its DataStore) or linked
    from elsewhere, and what the link checker of the portal found."""
    resources = module.own_resources(dataset)
    kinds = [module.address_kind(resource) for resource in resources]
    formats = sorted({str(resource.get("format") or "").strip().upper() for resource in resources} - {""})
    checked = [resource for resource in resources if isinstance(resource.get("archiver"), dict)]
    return {
        "resources": len(resources),
        "formats": "; ".join(formats),
        "on_portal": sum(1 for kind in kinds if kind in ("portal", "datastore")),
        "linked": sum(1 for kind in kinds if kind not in ("portal", "datastore", "none")),
        "link_checked": len(checked),
        "link_broken": sum(1 for resource in checked if resource["archiver"].get("is_broken") is True),
    }


# ---------------------------------------------------------------------------
# Removed datasets and their traces
# ---------------------------------------------------------------------------

def removed_datasets(first_records: list[dict], second_records: list[dict]) -> tuple[list[dict], list[dict]]:
    """The datasets of the first snapshot whose identifier no record of the second holds, and those that the second
    holds as another type of record."""
    second = {record.get("id"): record for record in second_records}
    datasets = [record for record in first_records if kind_of(record) == "dataset"]
    removed = [record for record in datasets if record.get("id") not in second]
    other_type = [record for record in datasets
                  if record.get("id") in second and kind_of(second[record.get("id")]) != "dataset"]
    return removed, other_type


def index_records(module, first_records: list[dict], second_records: list[dict]) -> dict:
    """Look-ups on the two snapshots for the traces a to d."""
    first_ids = {record.get("id") for record in first_records}
    index = {"first_ids": first_ids, "second_ids": {record.get("id") for record in second_records},
             "new_by_title": defaultdict(list),
             "by_name": defaultdict(list), "by_address": defaultdict(list), "first_by_title": defaultdict(list)}
    for record in second_records:
        if record.get("id") not in first_ids:
            index["new_by_title"][title_key(record)].append(record)
        if record.get("name"):
            index["by_name"][record["name"]].append(record)
        for address in addresses_of(module, record):
            index["by_address"][address].append(record)
    for record in first_records:
        if kind_of(record) == "dataset":
            index["first_by_title"][title_key(record)].append(record)
    return index


def addresses_of(module, record: dict) -> set[str]:
    return {str(resource.get("url") or "").strip() for resource in module.own_resources(record)} - {""}


def unique(records) -> list[dict]:
    found = {}
    for record in records:
        found.setdefault(record.get("id"), record)
    return sorted(found.values(), key=page_path)


def traces_of(module, dataset: dict, index: dict) -> dict:
    """The traces a to d of one removed dataset on the second snapshot. Trace c is split into new records and records
    that were already on the first snapshot; for it, the number of addresses that every record shares with the
    dataset."""
    key = title_key(dataset)
    own_id = dataset.get("id")
    shared: Counter = Counter()
    holders = {}
    for address in addresses_of(module, dataset):
        for record in unique(index["by_address"].get(address, [])):
            if record.get("id") != own_id:
                shared[record.get("id")] += 1
                holders[record.get("id")] = record
    same = [record for record in holders.values() if publisher_key(record) == key[0]]
    other = [record for record in holders.values() if publisher_key(record) != key[0]]
    return {
        "a": unique(index["new_by_title"].get(key, [])),
        "b": unique(record for record in index["by_name"].get(dataset.get("name") or "", [])
                    if record.get("id") != own_id),
        "c_new": unique(record for record in same if record.get("id") not in index["first_ids"]),
        "c_existing": unique(record for record in same if record.get("id") in index["first_ids"]),
        "c_other": unique(other),
        "d": unique(record for record in index["first_by_title"].get(key, [])
                    if record.get("id") != own_id and record.get("id") in index["second_ids"]),
        "shared": shared,
    }


def paths(records: list[dict]) -> str:
    return "; ".join(page_path(record) for record in records)


# ---------------------------------------------------------------------------
# The portal today
# ---------------------------------------------------------------------------

def ask_portal(session: requests.Session, api_url: str, dataset_id: str) -> dict:
    """One dataset through package_show. Network errors, HTTP 429 and 5xx are tried again with an increasing wait;
    every other answer is kept as it comes."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        item = {"id": dataset_id, "requested_utc": utc_now(), "attempts": attempt, "url": None, "http_status": None,
                "body": None}
        try:
            response = session.get(api_url + "package_show", params={"id": dataset_id}, headers=HEADERS,
                                   timeout=TIMEOUT_SECONDS)
        except requests.RequestException as error:
            item["error"] = f"{type(error).__name__}: {error}"
            temporary = True
        else:
            item["url"] = response.url
            item["http_status"] = response.status_code
            try:
                item["body"] = response.json()
            except ValueError:
                item["text"] = response.text[:2000]
            temporary = response.status_code == 429 or response.status_code >= 500
        if not temporary or attempt == MAX_ATTEMPTS:
            return item
        time.sleep(RETRY_WAIT_SECONDS * attempt)
    raise RuntimeError("Unexpected control flow.")


def check_portal(datasets: list[dict], api_url: str) -> dict:
    """Asks the portal about every dataset, one after the other, and returns the answers with the time of the check."""
    started = utc_now()
    answers = []
    with requests.Session() as session:
        for number, dataset in enumerate(datasets, start=1):
            time.sleep(PAUSE_SECONDS)
            item = ask_portal(session, api_url, dataset["id"])
            item["name"] = dataset.get("name", "")
            answers.append(item)
            if number % PROGRESS_EVERY == 0 or number == len(datasets):
                print(f"  {number} of {len(datasets)} asked")
    return {
        "checked_utc_start": started,
        "checked_utc_end": utc_now(),
        "action": api_url + "package_show",
        "pause_seconds": PAUSE_SECONDS,
        "certificates": CERTIFICATES,
        "datasets": len(datasets),
        "requests": sum(item["attempts"] for item in answers),
        "answers": answers,
    }


def portal_state(answer: dict | None) -> str:
    """The reading of an answer of package_show for a request without a login (CKAN 2.11.3)."""
    if answer is None:
        return NOT_CHECKED
    status = answer.get("http_status")
    body = answer.get("body") if isinstance(answer.get("body"), dict) else {}
    if status == 200 and body.get("success") is True and isinstance(body.get("result"), dict):
        result = body["result"]
        return ACTIVE if result.get("state") == "active" and not result.get("private") else NOT_PUBLIC
    error = body.get("error") if isinstance(body.get("error"), dict) else {}
    if status == 403 and error.get("__type") == "Authorization Error":
        return NOT_PUBLIC
    if status == 404 and error.get("__type") == "Not Found Error":
        return NOT_FOUND
    return NO_ANSWER


def newest_status() -> Path | None:
    files = sorted(RAW_DIR.glob("removed_status_????-??-??.json"))
    return files[-1] if files else None


def read_status(path: Path) -> tuple[dict[str, dict], str]:
    """The stored answers, by identifier, and the day of the check."""
    if not path.exists():
        raise SystemExit(f"File not found: {relative(path)}")
    document = json.loads(path.read_text(encoding="utf-8"))
    answers = {str(item.get("id")): item for item in document.get("answers") or [] if isinstance(item, dict)}
    day = str(document.get("checked_utc_start") or "")[:10]
    return answers, day


# ---------------------------------------------------------------------------
# Reasons
# ---------------------------------------------------------------------------

def propose_reason(row: dict) -> tuple[int, str, str]:
    """The first reason that applies, with its basis (evidence or conjecture)."""
    if row["portal_status"] == ACTIVE:
        number = 1
    elif row["trace_a"] or row["trace_b"] or row["trace_c_new"]:
        number = 2
    elif row["trace_d"] or row["trace_c_existing"]:
        number = 3
    elif row["origin"] == "harvested":
        number = 4
    elif int(row["removed_same_organisation"]) >= ORGANISATION_CLEARING:
        number = 5
    else:
        number = 6
    return (number, *REASONS[number])


def created_on(record: dict) -> str:
    return str(record.get("metadata_created") or "")[:10]


def shared_addresses(found: dict, record: dict) -> str:
    count = found["shared"][record.get("id")]
    return "the address of 1 resource" if count == 1 else f"the addresses of {count} resources"


def evidence_of(number: int, row: dict, found: dict, checked_on: str) -> str:
    """What the proposed reason rests on, in one line."""
    parts = []
    if number == 1:
        parts.append(f"the portal answered on {checked_on} with the dataset, active and public")
    elif number == 2:
        parts += [f"a: {page_path(record)}, created {created_on(record)}" for record in found["a"]]
        parts += [f"b: {page_path(record)}, created {created_on(record)}" for record in found["b"]]
        parts += [f"c: {page_path(record)}, created {created_on(record)}, holds {shared_addresses(found, record)}"
                  for record in found["c_new"]]
    elif number == 3:
        parts += [f"d: {page_path(record)} has the same title and organisation and is still on the portal"
                  for record in found["d"]]
        parts += [f"c: {page_path(record)} holds {shared_addresses(found, record)} and was already on the first "
                  "snapshot" for record in found["c_existing"]]
    elif number == 4:
        parts.append(f"harvested from {row['harvest_source']}; no trace a to d")
    else:
        removed = int(row["removed_same_organisation"])
        parts.append(f"{removed} dataset{'s' if removed != 1 else ''} of {row['organisation'] or 'the organisation'} "
                     f"removed between the snapshots; no trace a to d")
    if number != 2 and found["c_other"]:
        parts.append("the address of a resource is also held by " + ", ".join(
            f"{page_path(record)} ({organisation_of(record)})" for record in found["c_other"]))
    state = row["portal_status"]
    if number != 1 and state != NOT_CHECKED:
        http = row["portal_http_status"] if row["portal_http_status"] != "" else "no HTTP answer"
        parts.append(f"portal on {checked_on}: {SHORT_STATES[state]} ({http})")
    return "; ".join(parts)


# ---------------------------------------------------------------------------
# Rows and report
# ---------------------------------------------------------------------------

def build_rows(module, first_records: list[dict], second_records: list[dict], removed: list[dict],
               checks: dict[str, dict], mqa: dict[str, dict], answers: dict[str, dict], checked_on: str) -> list[dict]:
    """One row per removed dataset: its description, its traces, the answer of the portal and the proposed reason."""
    index = index_records(module, first_records, second_records)
    first_ids = {record.get("id") for record in first_records}
    removed_by_organisation = Counter(organisation_key(record) for record in removed)
    removed_by_source = Counter(extra_value(record, HARVEST_SOURCE) for record in removed
                                if extra_value(record, HARVEST_SOURCE))
    first_by_organisation = Counter(organisation_key(record) for record in first_records if kind_of(record) == "dataset")
    second_by_organisation = Counter(organisation_key(record) for record in second_records
                                     if kind_of(record) == "dataset")
    new_by_organisation: dict[str, Counter] = defaultdict(Counter)
    new_by_publisher: dict[str, list[dict]] = defaultdict(list)
    for record in second_records:
        if record.get("id") not in first_ids:
            new_by_organisation[organisation_key(record)][kind_of(record)] += 1
            new_by_publisher[publisher_key(record)].append(record)

    rows = []
    for dataset in sorted(removed, key=lambda r: (organisation_of(r), module.visible_text(r.get("title")), r.get("id"))):
        key = organisation_key(dataset)
        origin, source = origin_of(dataset)
        found = traces_of(module, dataset, index)
        answer = answers.get(str(dataset.get("id")))
        tracking = dataset.get("tracking_summary") or {}
        check = checks.get(dataset.get("id"), {})
        record_mqa = mqa.get(dataset.get("id"), {})
        new_kinds = new_by_organisation.get(key, Counter())
        row = {
            "id": dataset.get("id"),
            "name": dataset.get("name") or "",
            "title": module.visible_text(dataset.get("title")),
            "organisation": organisation_of(dataset),
            "address": page_address(page_path(dataset)),
            "themes": "; ".join(str(theme).rstrip("/").rsplit("/", 1)[-1] for theme in as_list(dataset.get("theme"))),
            "keywords": "; ".join(tag_names(dataset)),
            "origin": origin,
            "harvest_source": source,
            "created": created_on(dataset),
            "modified": str(dataset.get("metadata_modified") or "")[:10],
            **resource_facts(module, dataset),
            "views_total": int(tracking.get("total") or 0),
            "views_recent": int(tracking.get("recent") or 0),
            "mqa_final": record_mqa.get("final", ""),
            "mqa_band": record_mqa.get("band", ""),
            **{column: check.get(column, "") for column in SCORE_COLUMNS},
            "trace_a": paths(found["a"]),
            "trace_b": paths(found["b"]),
            "trace_c_new": paths(found["c_new"]),
            "trace_c_existing": paths(found["c_existing"]),
            "trace_c_other_organisations": paths(found["c_other"]),
            "trace_d": paths(found["d"]),
            "removed_same_organisation": removed_by_organisation[key],
            "removed_same_source": removed_by_source[source] if source else "",
            "organisation_first": first_by_organisation[key],
            "organisation_second": second_by_organisation[key],
            "organisation_new_records": sum(new_kinds.values()),
            "organisation_new_types": "; ".join(f"{kind}: {count}" for kind, count in sorted(new_kinds.items())),
            "new_records_for_review": paths(unique(new_by_publisher.get(publisher_key(dataset), []))),
            "portal_status": portal_state(answer),
            "portal_http_status": "" if not answer or answer.get("http_status") is None else answer["http_status"],
            "portal_checked_utc": answer.get("requested_utc", "") if answer else "",
        }
        number, reason, basis = propose_reason(row)
        row.update({"reason_number": number, "reason": reason, "basis": basis,
                    "evidence": evidence_of(number, row, found, checked_on)})
        rows.append(row)
    return rows


def profile(module, datasets: list[dict], mqa: dict[str, dict]) -> dict:
    """Shares that describe a group of datasets, for the comparison of the removed datasets with the catalogue."""
    origins = Counter(origin_of(dataset)[0] for dataset in datasets)
    facts = [resource_facts(module, dataset) for dataset in datasets]
    finals = [float(mqa[dataset.get("id")]["final"]) for dataset in datasets
              if mqa.get(dataset.get("id"), {}).get("final", "") != ""]
    views = [int((dataset.get("tracking_summary") or {}).get("total") or 0) for dataset in datasets]
    return {
        "count": len(datasets),
        **{origin: origins[origin] for origin, _ in ORIGINS},
        "without_resources": sum(1 for fact in facts if fact["resources"] == 0),
        "with_portal_file": sum(1 for fact in facts if fact["on_portal"]),
        "with_broken": sum(1 for fact in facts if fact["link_broken"]),
        "mean_mqa": statistics.fmean(finals) if finals else None,
        "median_views": statistics.median(views) if views else None,
    }


def md_link(title: str, address: str) -> str:
    text = (title or address).replace("|", "/").replace("[", "(").replace("]", ")")
    return f"[{text}]({address})" if address else text


def md_cell(text) -> str:
    return str(text).replace("|", "/")


def build_summary(dates: tuple[str, str], snapshot_names: tuple[str, str], rows: list[dict], counts: dict,
                  status_name: str, checked_on: str, removed_profile: dict, catalogue_profile: dict) -> str:
    reasons = Counter(int(row["reason_number"]) for row in rows)
    states = Counter(row["portal_status"] for row in rows)
    with_trace = sum(1 for row in rows if any(row[key] for key, _ in TRACE_ROWS))
    other_only = sum(1 for row in rows if row["trace_c_other_organisations"]
                     and not (row["trace_c_new"] or row["trace_c_existing"]))

    lines = [
        f"# Datasets removed between the snapshots of {dates[0]} and {dates[1]}",
        "",
        f"A dataset is removed when its identifier, present in `{snapshot_names[0]}`, is held by no record of "
        f"`{snapshot_names[1]}`, of any type (`DECISIONS.md` #63). Every removed dataset is described from the metadata "
        "of the first snapshot only. Its traces on the second snapshot: a, a new record with the same title and "
        "organisation; b, another record with the same page name; c, another record of the same organisation with the "
        "address of one of its resources, new or already on the first snapshot; d, a dataset with the same title and "
        "organisation on the first snapshot that is still on the portal; e, how many datasets the organisation and the "
        "harvest source lost. For the traces, a renamed organisation counts as its new name ("
        + "; ".join(f"{old} → {new}" for old, new in SUCCESSORS.items())
        + "). The proposed reason is the first that applies: 1, back on the portal; 2, published again under a new "
        "identifier (a, b, or c with a new record); 3, duplicate removed (d, or c with a record already on the first "
        "snapshot); 4, left the harvest source (harvested, no trace); 5, cleared by the organisation (no trace, at "
        f"least {ORGANISATION_CLEARING} datasets of the organisation removed); 6, withdrawn alone. Reasons 1 to 3 rest "
        "on evidence, reasons 4 to 6 are conjectures. The reasons are proposals until the review.",
        "",
        "## Counts",
        "",
        "| Records | Count |",
        "| --- | ---: |",
        f"| datasets in the first snapshot ({dates[0]}) | {fmt_int(counts['first_datasets'])} |",
        f"| datasets in the second snapshot ({dates[1]}) | {fmt_int(counts['second_datasets'])} |",
        f"| removed: datasets of the first snapshot that the second does not hold as any record | {fmt_int(len(rows))} |",
        f"| datasets of the first snapshot that the second holds as another type of record | "
        f"{fmt_int(counts['other_type'])} |",
        f"| new records of the second snapshot: datasets · decisions · data services | "
        f"{fmt_int(counts['new'].get('dataset', 0))} · {fmt_int(counts['new'].get('decision', 0))} · "
        f"{fmt_int(counts['new'].get('data-service', 0))} |",
        "",
        "## Reasons",
        "",
        "| Reason | Basis | Datasets |",
        "| --- | --- | ---: |",
    ]
    for number, (reason, basis) in REASONS.items():
        lines.append(f"| {number}. {reason} | {basis} | {fmt_int(reasons[number])} |")
    lines += [
        f"| all | | {fmt_int(len(rows))} |",
        "",
        "## Traces on the second snapshot",
        "",
        "| Trace | Datasets |",
        "| --- | ---: |",
    ]
    for key, label in TRACE_ROWS:
        lines.append(f"| {label} | {fmt_int(sum(1 for row in rows if row[key]))} |")
    lines += [
        f"| at least one of a to d | {fmt_int(with_trace)} |",
        f"| none of a to d | {fmt_int(len(rows) - with_trace)} |",
        f"| address of a resource held only by records of other organisations (listed, not a trace) | "
        f"{fmt_int(other_only)} |",
        "",
        "## The portal today",
        "",
    ]
    if status_name:
        lines += [
            f"Answers of `package_show` stored in `data/raw/{status_name}` (asked on {checked_on}, without a login). "
            "CKAN 2.11.3 answers 403 when the dataset is still in the database but is not public (deleted or private) "
            "and 404 when no dataset has the identifier (purged, or never created).",
            "",
        ]
    else:
        lines += [
            "The portal was not asked. Reason 1 needs the check: `python scripts/24_removed_datasets.py --check-portal`.",
            "",
        ]
    lines += ["| Answer of package_show | Reading (CKAN 2.11.3) | Datasets |", "| --- | --- | ---: |"]
    for http, state in STATE_ROWS:
        lines.append(f"| {http} | {state} | {fmt_int(states[state])} |")

    by_organisation = defaultdict(list)
    for row in rows:
        by_organisation[row["organisation"]].append(row)
    lines += [
        "",
        "## By organisation",
        "",
        "| Organisation | Removed | Datasets on the first snapshot | Datasets on the second | New records between the "
        "snapshots |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for organisation, group in sorted(by_organisation.items(), key=lambda item: (-len(item[1]), item[0])):
        first = group[0]
        new = f"{first['organisation_new_records']}" + (f" ({first['organisation_new_types']})"
                                                         if first["organisation_new_types"] else "")
        lines.append(f"| {md_cell(organisation) or '-'} | {len(group)} | {first['organisation_first']} | "
                     f"{first['organisation_second']} | {new} |")
    sources = Counter(row["harvest_source"] for row in rows if row["harvest_source"])
    if sources:
        lines += ["", "| Harvest source | Removed |", "| --- | ---: |"]
        for source, count in sources.most_common():
            lines.append(f"| {md_cell(source)} | {count} |")

    def pair(key: str) -> str:
        return (f"| {fmt_int(removed_profile[key])} ({fmt_share(removed_profile[key], removed_profile['count'])}) | "
                f"{fmt_int(catalogue_profile[key])} ({fmt_share(catalogue_profile[key], catalogue_profile['count'])}) |")

    def number(value, digits: int) -> str:
        return "n/a" if value is None else f"{value:.{digits}f}"

    lines += [
        "",
        "## What kind of datasets",
        "",
        f"| Datasets | Removed ({fmt_int(removed_profile['count'])}) | All of the first snapshot "
        f"({fmt_int(catalogue_profile['count'])}) |",
        "| --- | ---: | ---: |",
    ]
    for origin, label in ORIGINS:
        lines.append(f"| {label} " + pair(origin))
    lines += [
        "| without any resource " + pair("without_resources"),
        "| with at least one resource uploaded on the portal (a file or a DataStore table) " + pair("with_portal_file"),
        "| with at least one resource that the link checker of the portal found broken " + pair("with_broken"),
        f"| mean final MQA score of the study (0 to 7.5) | {number(removed_profile['mean_mqa'], 2)} | "
        f"{number(catalogue_profile['mean_mqa'], 2)} |",
        f"| median views | {number(removed_profile['median_views'], 1)} | {number(catalogue_profile['median_views'], 1)} |",
        "",
        "Formats of the resources of the removed datasets (a dataset counts once for every format it has):",
        "",
        "| Format | Datasets |",
        "| --- | ---: |",
    ]
    formats = Counter(fmt for row in rows for fmt in row["formats"].split("; ") if fmt)
    for fmt, count in sorted(formats.items(), key=lambda item: (-item[1], item[0])):
        lines.append(f"| {md_cell(fmt)} | {count} |")
    lines += [
        f"| no format | {sum(1 for row in rows if not row['formats'])} |",
        "",
        f"Resources: {fmt_int(sum(int(row['resources']) for row in rows))}; uploaded on the portal or in its DataStore "
        f"{fmt_int(sum(int(row['on_portal']) for row in rows))}; linked from elsewhere "
        f"{fmt_int(sum(int(row['linked']) for row in rows))}; checked by the link checker of the portal "
        f"{fmt_int(sum(int(row['link_checked']) for row in rows))}, of which broken "
        f"{fmt_int(sum(int(row['link_broken']) for row in rows))}.",
        "",
        "## The removed datasets",
        "",
        "Addresses as on the first snapshot; the pages are gone from the portal.",
        "",
        "| Dataset | Organisation | Origin | Created | Portal today | Reason | Evidence |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        origin = row["origin"] + (f": {row['harvest_source']}" if row["harvest_source"] else "")
        lines.append(f"| {md_link(row['title'], row['address'])} | {md_cell(row['organisation'])} | {md_cell(origin)} | "
                     f"{row['created']} | {row['portal_status']} | {row['reason_number']}. {row['reason']} "
                     f"({row['basis']}) | {md_cell(row['evidence'])} |")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main program
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Datasets removed between two snapshots of the catalogue.")
    parser.add_argument("--first", type=Path, default=FIRST_SNAPSHOT, help="first snapshot (default: 2026-10-24)")
    parser.add_argument("--second", type=Path, default=SECOND_SNAPSHOT, help="second snapshot (default: 2026-11-25)")
    parser.add_argument("--check-portal", action="store_true",
                        help="ask the portal about every removed dataset first (package_show, one request per second)")
    parser.add_argument("--status", type=Path, default=None,
                        help="stored check to read (default: the newest data/raw/removed_status_<date>.json)")
    args = parser.parse_args(argv)

    module = load_metadata_checks()
    first_path = args.first if args.first.is_absolute() else ROOT / args.first
    second_path = args.second if args.second.is_absolute() else ROOT / args.second
    dates = (module.snapshot_date(first_path), module.snapshot_date(second_path))
    if dates[1] <= dates[0]:
        raise SystemExit(f"The second snapshot ({dates[1]}) is not later than the first ({dates[0]}).")
    checks_file = PROCESSED_DIR / f"metadata_checks_{dates[0]}.csv"
    mqa_file = PROCESSED_DIR / f"mqa_records_{dates[0]}.csv"
    for path, script in ((checks_file, "04_metadata_checks.py"), (mqa_file, "21_mqa.py")):
        if not path.exists():
            raise SystemExit(f"File not found: {relative(path)}. Run {script} on the first snapshot first.")

    print(f"Snapshots: {relative(first_path)} and {relative(second_path)}")
    first_records = read_records(first_path)
    second_records = read_records(second_path)
    removed, other_type = removed_datasets(first_records, second_records)

    if args.check_portal:
        print(f"Asking the portal about {len(removed)} datasets ({API_URL}package_show, "
              f"one request every {PAUSE_SECONDS:g} second{'s' if PAUSE_SECONDS != 1 else ''})")
        document = check_portal([{"id": record.get("id"), "name": record.get("name") or ""} for record in removed],
                                API_URL)
        document["snapshots"] = [first_path.name, second_path.name]
        document["software"] = {"script": "scripts/24_removed_datasets.py", "python": platform.python_version(),
                                "requests": requests.__version__}
        status_path = RAW_DIR / f"removed_status_{dt.date.today().isoformat()}.json"
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status_path.write_text(json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(f"Answers stored: {relative(status_path)} ({document['requests']} requests)")
    elif args.status is not None:
        status_path = args.status if args.status.is_absolute() else ROOT / args.status
    else:
        status_path = newest_status()
    answers, checked_on = read_status(status_path) if status_path else ({}, "")

    checks = {row["id"]: row for row in read_table(checks_file)}
    mqa = {row["id"]: row for row in read_table(mqa_file)}
    rows = build_rows(module, first_records, second_records, removed, checks, mqa, answers, checked_on)

    first_ids = {record.get("id") for record in first_records}
    counts = {
        "first_datasets": sum(1 for record in first_records if kind_of(record) == "dataset"),
        "second_datasets": sum(1 for record in second_records if kind_of(record) == "dataset"),
        "other_type": len(other_type),
        "new": Counter(kind_of(record) for record in second_records if record.get("id") not in first_ids),
    }
    removed_profile = profile(module, removed, mqa)
    catalogue_profile = profile(module, [record for record in first_records if kind_of(record) == "dataset"], mqa)

    table_file = PROCESSED_DIR / f"removed_datasets_{dates[1]}.csv"
    summary_file = OUT_DIR / f"removed_{dates[1]}" / "summary.md"
    write_table(table_file, rows, COLUMNS)
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(build_summary(dates, (first_path.name, second_path.name), rows, counts,
                                          status_path.name if status_path else "", checked_on, removed_profile,
                                          catalogue_profile), encoding="utf-8", newline="\n")

    reasons = Counter(int(row["reason_number"]) for row in rows)
    states = Counter(row["portal_status"] for row in rows)
    print(f"Datasets: {fmt_int(counts['first_datasets'])} in the first snapshot, {fmt_int(counts['second_datasets'])} "
          f"in the second; removed {fmt_int(len(rows))}; held by the second as another type of record "
          f"{fmt_int(len(other_type))}")
    print("Portal: " + (f"check of {checked_on} ({relative(status_path)}): " if status_path else "")
          + ", ".join(f"{state} {states[state]}" for state in (ACTIVE, NOT_PUBLIC, NOT_FOUND, NO_ANSWER, NOT_CHECKED)
                      if states[state]))
    print("Proposed reasons: " + ", ".join(f"{number}. {REASONS[number][0]} {reasons[number]}" for number in REASONS))
    print(f"Written: {relative(table_file)}, {relative(summary_file)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
