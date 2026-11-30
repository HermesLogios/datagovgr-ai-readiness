r"""
20_mqa_reference.py
Phase 3, Metadata Quality Assessment (MQA): the reference lists of the indicators of vocabulary use
(criteria/mqa_mapping.md, rules epsilon and epsilon1).

What it does, in order:
  1. Downloads the two lists of data.europa.eu that mark file types of the EU file-type vocabulary as machine-readable
     and as non-proprietary, from the vocabulary repository of data.europa.eu at a fixed commit, and checks that each
     file is the one read on 2026-11-29 (SHA-256).
  2. Downloads the EU licence vocabulary and the EU access-right vocabulary of the Publications Office of the EU:
     first the authority table itself (content negotiation, RDF/XML), otherwise its SPARQL endpoint.
  3. Downloads the register of media types of IANA (media-types.xml).
  4. Writes, in data/reference:
       - mqa_machine_readable.csv and mqa_non_proprietary.csv (code, uri);
       - eu_licence.csv and eu_access_right.csv (code, label_en, uri);
       - iana_media_types.csv (media_type, registry);
       - mqa_reference_manifest.csv: for every file, its source, the date of retrieval, the SHA-256 of the
         downloaded source and the number of rows.

Usage (from the project root, with the .venv activated):
    python scripts\20_mqa_reference.py

Requests go to gitlab.com, publications.europa.eu and www.iana.org only; none to data.gov.gr. Certificates are
checked through the trust store of the operating system when the package truststore is installed
(requirements.txt); otherwise through the certificates bundled with requests.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import csv
import hashlib
import io
import sys
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

try:
    import truststore
    truststore.inject_into_ssl()
    CERTIFICATES = "trust store of the operating system"
except ImportError:
    CERTIFICATES = "certificates bundled with requests"

import requests

ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DIR = ROOT / "data" / "reference"
MANIFEST = "mqa_reference_manifest.csv"
USER_AGENT = "datagovgr-ai-readiness/0.1 (research project; GFOSS internship)"
TIMEOUT_SECONDS = 120

GITLAB_COMMIT = "26e51fb388f80a16beaf7b4e73c87fbef1472e6e"
GITLAB_RAW = "https://gitlab.com/dataeuropa/vocabularies/-/raw/{commit}/{name}"
# output file, source file, mark, SHA-256 of the source read on 2026-11-29, number of codes
FORMAT_LISTS = (
    ("mqa_machine_readable.csv", "piveau-machine-readable-format.rdf", "isMachineReadable",
     "cb2aaaf66018bf9d14d444c89cf12cd0d586d8c307df9cf4db4a411878b13e4b", 21),
    ("mqa_non_proprietary.csv", "piveau-non-proprietary-format.rdf", "isNonProprietary",
     "c280822e5d133e2f2a5c94136f131f246dbc223006f220d57176948d98830cc5", 29),
)
# output file, concept scheme, a code that the vocabulary must hold
EU_VOCABULARIES = (
    ("eu_licence.csv", "http://publications.europa.eu/resource/authority/licence", "CC_BY_4_0"),
    ("eu_access_right.csv", "http://publications.europa.eu/resource/authority/access-right", "PUBLIC"),
)
SPARQL_ENDPOINT = "https://publications.europa.eu/webapi/rdf/sparql"
SPARQL_QUERY = """PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?uri (SAMPLE(?label) AS ?label_en) WHERE {{
  ?uri skos:inScheme <{scheme}> .
  OPTIONAL {{ ?uri skos:prefLabel ?label . FILTER(lang(?label) = "en") }}
}} GROUP BY ?uri ORDER BY ?uri"""
IANA_URL = "https://www.iana.org/assignments/media-types/media-types.xml"
IANA_EXPECTED = "text/csv"

RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
EDP = "{https://europeandataportal.eu/voc#}"
SKOS = "{http://www.w3.org/2004/02/skos/core#}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
IANA = "{http://www.iana.org/assignments}"


class ListError(RuntimeError):
    """A list could not be downloaded or is not the expected one."""


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def download(session: requests.Session, url: str, **options) -> bytes:
    response = session.get(url, timeout=TIMEOUT_SECONDS, **options)
    if response.status_code != 200:
        raise ListError(f"HTTP {response.status_code} from {url}")
    return response.content


def parse_format_list(content: bytes, mark: str) -> list[tuple[str, str]]:
    """Codes and addresses of the file types marked true in a list of data.europa.eu (RDF/XML)."""
    root = ElementTree.fromstring(content)
    rows = []
    for node in root:
        uri = (node.get(RDF + "about") or "").strip()
        marked = any(child.tag == EDP + mark and (child.text or "").strip().lower() == "true" for child in node)
        if uri and marked:
            rows.append((uri.rstrip("/").rsplit("/", 1)[-1].upper(), uri))
    return sorted(set(rows))


def parse_vocabulary_rdf(content: bytes, scheme: str) -> list[tuple[str, str, str]]:
    """Concepts of a concept scheme in an RDF/XML file: code (last part of the address), English label, address."""
    root = ElementTree.fromstring(content)
    in_scheme, labels = set(), {}
    for node in root.iter():
        uri = node.get(RDF + "about")
        if not uri:
            continue
        for child in node:
            if child.tag == SKOS + "inScheme" and child.get(RDF + "resource") == scheme:
                in_scheme.add(uri)
            elif child.tag == SKOS + "prefLabel" and (child.get(XML_LANG) or "").lower().startswith("en"):
                text = (child.text or "").strip()
                if text:
                    labels.setdefault(uri, text)
    return sorted((uri.rstrip("/").rsplit("/", 1)[-1], labels.get(uri, ""), uri) for uri in in_scheme)


def parse_vocabulary_csv(content: bytes) -> list[tuple[str, str, str]]:
    """Concepts of the CSV answer of the SPARQL endpoint (columns uri and label_en)."""
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    rows = []
    for row in reader:
        uri = (row.get("uri") or "").strip()
        if uri:
            rows.append((uri.rstrip("/").rsplit("/", 1)[-1], (row.get("label_en") or "").strip(), uri))
    return sorted(set(rows))


def parse_iana(content: bytes) -> list[tuple[str, str]]:
    """Media types of the IANA register (type/subtype in lower case) with the register that lists them."""
    root = ElementTree.fromstring(content)
    rows = set()
    for registry in root.iter(IANA + "registry"):
        registry_id = registry.get("id") or ""
        for record in registry.findall(IANA + "record"):
            template = record.find(IANA + "file")
            text = (template.text or "").strip() if template is not None and template.get("type") == "template" else ""
            name = (record.findtext(IANA + "name") or "").strip()
            if "/" not in text:
                text = f"{registry_id}/{name.split()[0]}" if name else ""
            if text:
                rows.add((text.lower(), registry_id))
    return sorted(rows)


def eu_vocabulary(session: requests.Session, scheme: str, expected: str) -> tuple[list, bytes, str]:
    """Concepts of an EU vocabulary, the downloaded source and its address."""
    failures = []
    try:
        content = download(session, scheme, headers={"Accept": "application/rdf+xml"})
        rows = parse_vocabulary_rdf(content, scheme)
        if any(code == expected for code, _, _ in rows):
            return rows, content, scheme + " (RDF/XML)"
        failures.append(f"{scheme}: {len(rows)} concepts, without {expected}")
    except (requests.RequestException, ListError, ElementTree.ParseError) as error:
        failures.append(f"{scheme}: {error}")
    try:
        content = download(session, SPARQL_ENDPOINT,
                           params={"query": SPARQL_QUERY.format(scheme=scheme), "format": "text/csv"})
        rows = parse_vocabulary_csv(content)
        if any(code == expected for code, _, _ in rows):
            return rows, content, SPARQL_ENDPOINT + " (SPARQL, scheme " + scheme + ")"
        failures.append(f"{SPARQL_ENDPOINT}: {len(rows)} concepts, without {expected}")
    except (requests.RequestException, ListError) as error:
        failures.append(f"{SPARQL_ENDPOINT}: {error}")
    raise ListError("; ".join(failures))


def write_rows(path: Path, header: list[str], rows: list) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    today = date.today().isoformat()
    manifest = []
    print(f"Certificates: {CERTIFICATES}")
    try:
        for output, source, mark, expected_hash, expected_count in FORMAT_LISTS:
            url = GITLAB_RAW.format(commit=GITLAB_COMMIT, name=source)
            content = download(session, url)
            if sha256(content) != expected_hash:
                raise ListError(f"{source}: SHA-256 {sha256(content)}, expected {expected_hash}")
            rows = parse_format_list(content, mark)
            if len(rows) != expected_count:
                raise ListError(f"{source}: {len(rows)} codes, expected {expected_count}")
            write_rows(REFERENCE_DIR / output, ["code", "uri"], rows)
            manifest.append((output, url, today, sha256(content), len(rows)))
        for output, scheme, expected in EU_VOCABULARIES:
            rows, content, source = eu_vocabulary(session, scheme, expected)
            write_rows(REFERENCE_DIR / output, ["code", "label_en", "uri"], rows)
            manifest.append((output, source, today, sha256(content), len(rows)))
        content = download(session, IANA_URL)
        rows = parse_iana(content)
        if not any(media == IANA_EXPECTED for media, _ in rows):
            raise ListError(f"{IANA_URL}: {len(rows)} media types, without {IANA_EXPECTED}")
        write_rows(REFERENCE_DIR / "iana_media_types.csv", ["media_type", "registry"], rows)
        manifest.append(("iana_media_types.csv", IANA_URL, today, sha256(content), len(rows)))
    except (requests.RequestException, ListError, ElementTree.ParseError) as error:
        print(f"Failed: {error}", file=sys.stderr)
        return 1
    write_rows(REFERENCE_DIR / MANIFEST, ["file", "source", "retrieved", "source_sha256", "rows"], manifest)
    for output, source, _, digest, count in manifest:
        written = sha256((REFERENCE_DIR / output).read_bytes())
        print(f"{output}: {count} rows, source SHA-256 {digest[:16]}, file SHA-256 {written[:16]}")
    print(f"Written in {REFERENCE_DIR}: {len(manifest)} lists and {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
