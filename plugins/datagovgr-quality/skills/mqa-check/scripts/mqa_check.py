r"""
mqa_check.py
The Metadata Quality Assessment (MQA) of data.europa.eu, current methodology (0 to 7.5), for records of the open data
portal data.gov.gr, measured on what the DCAT-AP export of the portal writes (mqa.py; the mapping is described in
references/mapping.md). The same engine computes the scores of the repository datagovgr-ai-readiness.

Usage:
    python mqa_check.py troxaia-atyxhmata
    python mqa_check.py https://data.gov.gr/dataset/troxaia-atyxhmata --format json
    python mqa_check.py --file reply.json
    python mqa_check.py troxaia-atyxhmata --file catalog_2026-10-24.jsonl.gz
    python mqa_check.py --file catalog_2026-10-24.jsonl.gz --catalogue --csv scores.csv

A record named without a file (by name, identifier or address) is read from the catalogue API of the portal
(package_search), and so are the data services of the portal that its access-service addresses name. A file is a reply
of package_show or package_search, a single record or a list of records (.json), or a catalogue snapshot (.jsonl or
.jsonl.gz); a file is read without any request. Only the Python standard library is used.

Exit codes: 0 when the assessment is written, 1 when the input names no record or the portal gives no usable answer.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mqa  # noqa: E402

BASE_URL_VARIABLE = "DATAGOVGR_BASE_URL"
DEFAULT_BASE_URL = "https://data.gov.gr"
USER_AGENT = "datagovgr-ai-readiness-mqa-check/1.0 (research project; GFOSS internship)"
TIMEOUT_SECONDS = 60
ATTEMPTS = 2
PAUSE_SECONDS = 1.0
PORTAL_HOSTS = ("data.gov.gr", "www.data.gov.gr", "new.data.gov.gr")
PAGE_KINDS = ("dataset", "dataset_series", "data-service", "decision")
NAME = re.compile(r"[a-z0-9_-]{2,100}")
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
EXPORT_SUFFIX = re.compile(r"\.(jsonld|rdf|xml|ttl|n3)$")
RECORD_PAGE = "https://data.gov.gr/dataset/{}"

# Indicators that the export never writes, so no field of the portal can raise them (references/mapping.md).
NEVER_WRITTEN = {"dataset": {"relation", "adms_identifier", "provenance"},
                 "distribution": {"documentation", "status"}}
# The field of the portal behind each indicator that a publisher can fill.
FIELDS = {
    "dataset": {
        "title": "title", "description": "notes", "keyword": "tags", "theme": "theme",
        "spatial": "spatial_coverage", "temporal": "temporal_coverage", "legislation": "applicable_legislation",
        "publisher": "publisher (or the organisation)", "contact_point": "contact",
        "access_rights_vocabulary": "access_rights, as a concept of the EU access-right vocabulary",
        "access_rights": "access_rights",
    },
    "distribution": {
        "description": "description", "title": "name", "access_url": "access_url, a valid address",
        "format": "format", "access_url_test": "access_url, an address that answers (tested by a request)",
        "download_url": "download_url, a valid address",
        "download_url_test": "download_url, an address that answers (tested by a request)",
        "media_type": "mimetype", "byte_size": "size",
        "format_vocabulary": "format, as a code of the EU file-type vocabulary",
        "non_proprietary": "format, a non-proprietary format", "machine_readable": "format, a machine-readable format",
        "media_type_vocabulary": "mimetype, a type of the IANA register", "license": "license",
        "license_vocabulary": "license, as a concept of the EU licence vocabulary", "rights": "rights",
    },
}


class InputError(ValueError):
    """An input that names no record, or a portal that gives no usable answer."""


# Input

def parse_identifier(text: str) -> tuple[str, str]:
    """(field, value): the name or the identifier of a record, from a name, an identifier or the address of its page."""
    value = text.strip()
    if not value:
        raise InputError("no record given")
    if "/" in value:
        parts = urlsplit(value if "://" in value else "https://" + value)
        host = (parts.hostname or "").lower()
        if host not in PORTAL_HOSTS:
            raise InputError(f"the address is not on data.gov.gr (found '{host}')")
        segments = [segment for segment in parts.path.split("/") if segment]
        position = next((index for index, segment in enumerate(segments) if segment in PAGE_KINDS), None)
        if position is None or position + 1 >= len(segments):
            raise InputError("the address is not the page of a record of data.gov.gr "
                             "(expected data.gov.gr/dataset/ and a name)")
        value = EXPORT_SUFFIX.sub("", segments[position + 1])
    value = value.lower()
    if UUID.fullmatch(value):
        return "id", value
    if NAME.fullmatch(value):
        return "name", value
    raise InputError("not a name, an identifier or the address of a record of data.gov.gr")


def portal_base_url() -> str:
    """Address of the portal: data.gov.gr, or the value of the environment variable DATAGOVGR_BASE_URL."""
    return os.environ.get(BASE_URL_VARIABLE, DEFAULT_BASE_URL).rstrip("/")


def search(base: str, field: str, value: str, timeout: float) -> list:
    """Records of the catalogue API whose field equals the value (package_search, at most one record)."""
    address = f"{base}/api/3/action/package_search?" + urlencode({"fq": f'{field}:"{value}"', "rows": 1})
    failure = ""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            request = Request(address, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urlopen(request, timeout=timeout) as response:
                reply = json.loads(response.read().decode("utf-8"))
            if not (isinstance(reply, dict) and reply.get("success")):
                raise ValueError("the reply reports no success")
            return mqa.records_from_json(reply)
        except (URLError, OSError, ValueError) as error:
            failure = f"{type(error).__name__}: {error}"
            if attempt < ATTEMPTS:
                time.sleep(PAUSE_SECONDS)
    raise InputError(f"no usable answer from {base} ({failure}); the record can be given as a file instead (--file)")


def fetch_record(identifier: tuple[str, str], base: str, timeout: float) -> dict:
    field, value = identifier
    records = search(base, field, value, timeout)
    if not records:
        raise InputError(f"data.gov.gr has no record with the {field} '{value}'")
    return records[0]


def linked_service_names(record: dict) -> list:
    """Names of the data services of the portal that the access-service addresses of a record name, once each."""
    names = []
    for resource in record.get("resources") or []:
        if not isinstance(resource, dict) or mqa.is_bundle(resource):
            continue
        for address in mqa.service_addresses(resource):
            found = mqa.PORTAL_DATA_SERVICE.match(address)
            if found and found.group(1) not in names:
                names.append(found.group(1))
    return names


def fetch_services(names: list, base: str, timeout: float) -> tuple[dict, list]:
    """Records of the data services of the portal read from the portal, and the names that could not be read."""
    found, missing = {}, []
    for name in names:
        try:
            records = search(base, "name", name, timeout)
        except InputError:
            records = []
        service = next((item for item in records if item.get("type") == "data-service" and item.get("name") == name),
                       None)
        if service is None:
            missing.append(name)
        else:
            found[name] = service
    return found, missing


def select_record(records: list, identifier: tuple[str, str] | None) -> dict:
    """The record of a file that the identifier names, or the only record of the file."""
    if identifier is not None:
        field, value = identifier
        for record in records:
            if str(record.get(field) or "").lower() == value:
                return record
        raise InputError(f"the file has no record with the {field} '{value}'")
    if len(records) == 1:
        return records[0]
    raise InputError(f"the file holds {len(records)} records: name one of them, or ask for the whole file "
                     "with --catalogue")


# Assessment

def groups_of(result: mqa.RecordResult) -> int:
    return 1 + (1 if result.distributions else 0) + (1 if result.services else 0)


def improvements(result: mqa.RecordResult) -> list[dict]:
    """The indicators that a field of the portal can raise, with the gain in the final score if every entity met them."""
    groups = groups_of(result)
    rows = []
    for item in mqa.DATASET_INDICATORS:
        if result.dataset.indicators[item.key] or item.key in NEVER_WRITTEN["dataset"]:
            continue
        rows.append({"class": "dataset", "indicator": item.key, "label": item.label, "weight": item.weight,
                     "field": FIELDS["dataset"].get(item.key, ""), "missing": 1, "of": 1,
                     "gain": item.weight / groups})
    count = len(result.distributions)
    for item in mqa.DISTRIBUTION_INDICATORS:
        if item.key in NEVER_WRITTEN["distribution"]:
            continue
        missing = sum(1 for entity in result.distributions if not entity.indicators[item.key])
        if missing:
            rows.append({"class": "distribution", "indicator": item.key, "label": item.label, "weight": item.weight,
                         "field": FIELDS["distribution"].get(item.key, ""), "missing": missing, "of": count,
                         "gain": item.weight * missing / count / groups})
    rows.sort(key=lambda row: (-row["gain"], row["class"], row["label"]))
    return rows


def notes_of(result: mqa.RecordResult, missing_services: list) -> list[str]:
    notes = []
    bases = {}
    for entity in result.distributions:
        for basis in entity.basis.values():
            bases[basis] = bases.get(basis, 0) + 1
    if bases:
        notes.append("Accessibility tests of the distributions by basis: "
                     + "; ".join(f"{basis} {count}" for basis, count in sorted(bases.items(), key=lambda x: -x[1]))
                     + ". A test passes here only for an address that the link checker of the portal found working "
                       "(as recorded in the record) or for the page of the dataset on the portal; any other address "
                       "has no check and scores 0. data.europa.eu tests every address with a request on the day of "
                       "its measurement, so its result can differ.")
    described = [entity for entity in result.services if entity.origin != mqa.ORIGIN_ADDRESS]
    alone = [entity for entity in result.services if entity.origin == mqa.ORIGIN_ADDRESS]
    if described:
        notes.append(f"{len(described)} data service(s) described by the export: their endpoint test has no check here "
                     "and scores 0; data.europa.eu adds 0.25 for each endpoint that answers.")
    if alone:
        notes.append(f"{len(alone)} access-service address(es) written alone, without any description: each counts "
                     "as a data service with score 0 (rule zeta1 of the mapping), while data.europa.eu does not count "
                     "it. An address of a data service of the portal (data.gov.gr/data-service/<name>) lets the export "
                     "describe the service.")
    if missing_services:
        notes.append("Data services of the portal that could not be read, counted as addresses written alone: "
                     + ", ".join(missing_services) + ". Their records can be added to the input file.")
    if result.excluded:
        notes.append("Every distribution of the record is deprecated, so the record is left out of a catalogue score.")
    return notes


# Output

def number(value: float | None) -> str:
    return "-" if value is None else f"{value:.2f}"


def md(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def distribution_names(record: dict) -> dict:
    return {str(item.get("id")): str(item.get("name") or "") for item in record.get("resources") or []
            if isinstance(item, dict)}


def record_markdown(record: dict, result: mqa.RecordResult, source: str, missing_services: list) -> str:
    groups = [number(result.dataset.score)] + [number(value) for value in (result.distribution_mean, result.service_mean)
                                               if value is not None]
    lines = [
        f"# MQA of {md(result.title or result.name)}",
        "",
        f"Record `{result.name}` ({result.kind}), {RECORD_PAGE.format(result.name)}; read from {source}.",
        f"Current methodology of data.europa.eu ({mqa.METHOD_URL}), measured on what the DCAT-AP export of the "
        "portal writes for the record.",
        "",
        "## Score",
        "",
        "| What | Score |",
        "| --- | --- |",
        f"| Final score (0 to 7.5) | {number(result.final)}, {result.band} |",
        f"| Dataset | {number(result.dataset.score)} |",
        f"| Distributions: {len(result.distributions)}, mean | {number(result.distribution_mean)} |",
        f"| Data services: {len(result.services)}, mean | {number(result.service_mean)} |",
        "",
        f"Final score = ({' + '.join(groups)}) / {len(groups)}, the mean of the groups present.",
        "",
        "## Indicators of the dataset",
        "",
        "| Indicator | Property | Weight | Met |",
        "| --- | --- | --- | --- |",
    ]
    for item in mqa.DATASET_INDICATORS:
        lines.append(f"| {item.label} | {item.prop} | {item.weight} | {'yes' if result.dataset.indicators[item.key] else 'no'} |")
    if result.distributions:
        names = distribution_names(record)
        lines += ["", "## Distributions", "",
                  "| Distribution | Score | Format | Access URL test | Download URL test |",
                  "| --- | --- | --- | --- | --- |"]
        for entity in result.distributions:
            label = names.get(entity.key) or entity.key
            access = entity.basis.get("access_url_test", "")
            download = entity.basis.get("download_url_test", "")
            lines.append(f"| {md(label)} | {number(entity.score)} | {entity.format_kind} {md(entity.format_value)} | "
                         f"{access}: {'passed' if entity.indicators['access_url_test'] else 'failed'} | "
                         f"{download}: {'passed' if entity.indicators['download_url_test'] else 'failed'} |")
        lines += ["", "| Indicator of the distributions | Weight | Met in | Of |", "| --- | --- | --- | --- |"]
        for item in mqa.DISTRIBUTION_INDICATORS:
            met = sum(1 for entity in result.distributions if entity.indicators[item.key])
            lines.append(f"| {item.label} | {item.weight} | {met} | {len(result.distributions)} |")
    if result.services:
        lines += ["", "## Data services", "", "| Data service | Origin | Score | Indicators met |",
                  "| --- | --- | --- | --- |"]
        labels = {item.key: item.label for item in mqa.DATA_SERVICE_INDICATORS}
        for entity in result.services:
            met = ", ".join(labels[key] for key, value in entity.indicators.items() if value) or "none"
            lines.append(f"| {md(entity.key)} | {entity.origin} | {number(entity.score)} | {met} |")
    rows = improvements(result)
    lines += ["", "## What would raise the score", ""]
    if rows:
        lines += ["| Where | Indicator | Field of the portal | Missing in | Gain in the final score |",
                  "| --- | --- | --- | --- | --- |"]
        for row in rows:
            lines.append(f"| {row['class']} | {row['label']} | {md(row['field'])} | {row['missing']} of {row['of']} | "
                         f"+{row['gain']:.3f} |")
        lines += ["", "Each gain assumes the indicator met in every entity of its class, the other indicators unchanged. "
                  "Related resource, Identifier (ADMS) and Provenance of the dataset, and Documentation and Status "
                  "of the distributions, are never written by the export."]
    else:
        lines.append("No field of the portal can raise the score further.")
    notes = notes_of(result, missing_services)
    if notes:
        lines += ["", "## Notes", ""] + [f"- {note}" for note in notes]
    lines.append("")
    return "\n".join(lines)


def record_json(result: mqa.RecordResult, source: str, missing_services: list) -> str:
    document = mqa.result_as_dict(result)
    document.update({"read_from": source, "improvements": improvements(result),
                     "notes": notes_of(result, missing_services)})
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def catalogue_markdown(summary: dict, source: str) -> str:
    counted = summary["records"] - summary["excluded"]
    lines = [
        "# MQA of a catalogue of data.gov.gr",
        "",
        f"Read from {source}. Current methodology of data.europa.eu ({mqa.METHOD_URL}), measured on what the DCAT-AP "
        "export of the portal writes; every record is scored as a dataset.",
        "",
        "| What | Value |",
        "| --- | --- |",
        f"| Records scored | {counted:,} |",
        f"| Catalogue score (0 to 7.5) | {number(summary['catalogue_score'])} |",
        f"| Distributions / data services | {summary['distributions']:,} / {summary['services']:,} |",
        "",
        "| Band | Records |",
        "| --- | --- |",
    ]
    for name, count in summary["bands"].items():
        lines.append(f"| {name} | {count:,} |")
    lines += ["", "| Kind of record | Records | Mean final score |", "| --- | --- | --- |"]
    for kind, values in summary["kinds"].items():
        lines.append(f"| {kind} | {values['records']:,} | {number(values['mean'])} |")
    lines += ["", "| Origin of the data services | Data services | Records |", "| --- | --- | --- |"]
    for origin, values in summary["service_origins"].items():
        lines.append(f"| {origin} | {values['services']:,} | {values['records']:,} |")
    for title, key in (("dataset", "dataset"), ("distribution", "distribution"), ("data service", "data service")):
        lines += ["", f"## Indicators of the {title}", "", "| Indicator | Weight | Met | Of |",
                  "| --- | --- | --- | --- |"]
        for values in summary["coverage"][key].values():
            lines.append(f"| {values['label']} | {values['weight']} | {values['met']:,} | {values['total']:,} |")
    lines.append("")
    return "\n".join(lines)


def write_csv(path: Path, results: list) -> None:
    columns = ["name", "id", "kind", "title", "dataset_score", "distributions", "distribution_mean", "services",
               "service_mean", "final", "band", "excluded"]
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(columns)
        for item in results:
            writer.writerow([item.name, item.record_id, item.kind, item.title, f"{item.dataset.score:.4f}",
                             len(item.distributions), "" if item.distribution_mean is None else f"{item.distribution_mean:.4f}",
                             len(item.services), "" if item.service_mean is None else f"{item.service_mean:.4f}",
                             f"{item.final:.4f}", item.band, 1 if item.excluded else 0])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MQA of data.europa.eu for records of data.gov.gr.")
    parser.add_argument("record", nargs="?", help="name, identifier or address of a record of data.gov.gr")
    parser.add_argument("--file", type=Path, help="reply of the API, record, list of records or catalogue snapshot")
    parser.add_argument("--catalogue", action="store_true", help="score every record of the file")
    parser.add_argument("--format", choices=("md", "json"), default="md", help="output format (default md)")
    parser.add_argument("--csv", type=Path, help="with --catalogue: table of the scores of every record")
    parser.add_argument("--out", type=Path, help="write the output to this file instead of the screen")
    parser.add_argument("--timeout", type=float, default=TIMEOUT_SECONDS, help="seconds to wait for the portal")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        reference = mqa.load_reference()
    except FileNotFoundError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    try:
        identifier = parse_identifier(args.record) if args.record else None
        if args.file is None and identifier is None:
            raise InputError("give a record of data.gov.gr, a file, or both")
        if args.file is not None:
            if not args.file.is_file():
                raise InputError(f"no file at {args.file}")
            try:
                records = [item for item in mqa.read_records(args.file) if isinstance(item, dict)]
            except (OSError, ValueError) as error:
                raise InputError(f"the file cannot be read as JSON records ({type(error).__name__}: {error})")
            if not records:
                raise InputError("the file holds no record")
            source = f"the file {args.file.name}"
            if args.catalogue:
                results = mqa.assess_catalogue(records, reference)
                summary = mqa.summarise(results)
                text = (json.dumps(summary, indent=2, ensure_ascii=False) + "\n" if args.format == "json"
                        else catalogue_markdown(summary, source))
                if args.csv:
                    write_csv(args.csv, results)
            else:
                record = select_record(records, identifier)
                services = mqa.data_services_of(records)
                missing = [name for name in linked_service_names(record) if name not in services]
                result = mqa.assess_record(record, reference, data_services=services)
                text = (record_json(result, source, missing) if args.format == "json"
                        else record_markdown(record, result, source, missing))
        else:
            base = portal_base_url()
            record = fetch_record(identifier, base, args.timeout)
            services, missing = fetch_services(linked_service_names(record), base, args.timeout)
            result = mqa.assess_record(record, reference, data_services=services)
            source = f"the API of the portal ({base}) on {date.today().isoformat()}"
            text = (record_json(result, source, missing) if args.format == "json"
                    else record_markdown(record, result, source, missing))
    except InputError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.out:
        args.out.write_text(text, encoding="utf-8", newline="\n")
        print(f"Written: {args.out}")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
