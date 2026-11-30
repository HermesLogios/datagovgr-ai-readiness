"""Metadata Quality Assessment (MQA) of data.europa.eu, current methodology (DCAT-AP 3, scores 0 to 7.5).

The indicators are measured on what the DCAT-AP export of data.gov.gr writes for a record of the
portal. A record of the catalogue API of the portal (a line of a catalogue snapshot, or the record
returned by package_show or package_search) is mapped to the properties of the export, as observed
on the export and described in criteria/mqa_mapping.md, and each indicator scores its weight when
its condition holds.

Method (https://data.europa.eu/mqa/methodology): an entity (dataset, distribution or data service)
scores the sum of the weights of the indicators it meets, at most 7.5; the final score of a dataset
is the mean of its own score, the mean score of its distributions and the mean score of its embedded
data services, counting only the groups present; the catalogue score is the mean of the final scores.

The embedded data services of a dataset are the ones that the export writes for its distributions:
an access-service address written alone, without any property (rule zeta1), and the data services
that the export describes (rule zeta2): the data service of the portal that an access-service address
names, and the API of the DataStore of the portal for a resource held in it.

The module uses only the Python standard library, so that the same file can be copied unchanged into
the skill of the repository (plugins/datagovgr-quality/skills/mqa-check/scripts/mqa.py).
"""

import csv
import gzip
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

METHOD_URL = "https://data.europa.eu/mqa/methodology"
MAXIMUM = 7.5
BANDS = ((5.0, "Excellent"), (2.5, "Good"), (0.0, "Sufficient"))   # lower bound included

FILE_TYPE_PREFIX = "http://publications.europa.eu/resource/authority/file-type/"
IANA_PREFIX = "https://www.iana.org/assignments/media-types/"
PORTAL_DATASET_PAGE = re.compile(r"^https?://data\.gov\.gr/(?:el/|en/)?dataset/[^/?#\s]+/?$", re.IGNORECASE)
PORTAL_DATA_SERVICE = re.compile(r"^https?://(?:www\.|new\.)?data\.gov\.gr/(?:el/|en/)?data-service/([^/?#\s]+)/?$",
                                 re.IGNORECASE)
SERVICE_NODE = "https://data.gov.gr/dataset/{}/resource/{}/access-service"
DATASTORE_ENDPOINT = "https://data.gov.gr/api/action/datastore_search?resource_id={}&limit=5"
MEDIA_TYPE_TEXT = re.compile(r"^[A-Za-z]+/[A-Za-z0-9][\w.+-]*$")
URL_SCHEMES = ("http", "https", "ftp")
URL_FORBIDDEN = frozenset(' \t\r\n<>"{}|\\^`')
DEPRECATED_STATUS = (
    "http://purl.org/adms/status/Deprecated",
    "http://publications.europa.eu/resource/authority/dataset-status/DEPRECATED",
)

REFERENCE_FILES = {
    "file_types": "eu_file_type.csv",
    "machine_readable": "mqa_machine_readable.csv",
    "non_proprietary": "mqa_non_proprietary.csv",
    "licences": "eu_licence.csv",
    "access_rights": "eu_access_right.csv",
    "media_types": "iana_media_types.csv",
}
FORMAT_MAPPING_FILE = "mqa_format_mapping.csv"


@dataclass(frozen=True)
class Indicator:
    key: str
    label: str
    prop: str
    weight: float


DATASET_INDICATORS = (
    Indicator("title", "Title", "dct:title", 1.0),
    Indicator("description", "Description", "dct:description", 1.0),
    Indicator("keyword", "Keyword usage", "dcat:keyword", 0.5),
    Indicator("theme", "Categories", "dcat:theme", 0.5),
    Indicator("spatial", "Geo search", "dct:spatial", 0.5),
    Indicator("temporal", "Temporal coverage", "dct:temporal", 0.5),
    Indicator("modified", "Modification date", "dct:modified", 0.25),
    Indicator("issued", "Date of issue", "dct:issued", 0.25),
    Indicator("relation", "Related resource", "dct:relation", 0.25),
    Indicator("legislation", "Applicable legislation", "dcatap:applicableLegislation", 0.25),
    Indicator("identifier", "Identifier", "dct:identifier", 0.25),
    Indicator("landing_page", "Landing page", "dcat:landingPage", 0.25),
    Indicator("adms_identifier", "Identifier (ADMS)", "adms:identifier", 0.25),
    Indicator("publisher", "Publisher", "dct:publisher", 0.5),
    Indicator("contact_point", "Contact point", "dcat:contactPoint", 0.5),
    Indicator("access_rights_vocabulary", "Access rights vocabulary", "dct:accessRights", 0.25),
    Indicator("access_rights", "Access rights", "dct:accessRights", 0.25),
    Indicator("provenance", "Provenance", "dct:provenance", 0.25),
)

DISTRIBUTION_INDICATORS = (
    Indicator("description", "Description", "dct:description", 0.5),
    Indicator("title", "Title", "dct:title", 0.25),
    Indicator("issued", "Date of issue", "dct:issued", 0.25),
    Indicator("modified", "Modification date", "dct:modified", 0.25),
    Indicator("access_url", "Access URL", "dcat:accessURL", 1.0),
    Indicator("format", "Format", "dct:format", 0.5),
    Indicator("access_url_test", "Access URL accessibility test", "dcat:accessURL", 0.25),
    Indicator("download_url", "Download URL", "dcat:downloadURL", 0.25),
    Indicator("download_url_test", "Download URL accessibility test", "dcat:downloadURL", 0.25),
    Indicator("media_type", "Media type", "dcat:mediaType", 0.25),
    Indicator("byte_size", "File size", "dcat:byteSize", 0.25),
    Indicator("format_vocabulary", "Format from vocabulary", "dct:format", 0.5),
    Indicator("non_proprietary", "Non-proprietary", "dct:format", 0.5),
    Indicator("machine_readable", "Machine readable", "dct:format", 0.5),
    Indicator("media_type_vocabulary", "Media type from vocabulary", "dcat:mediaType", 0.25),
    Indicator("license", "License information", "dct:license", 0.5),
    Indicator("license_vocabulary", "License vocabulary", "dct:license", 0.5),
    Indicator("rights", "Rights", "dct:rights", 0.25),
    Indicator("documentation", "Documentation", "foaf:page", 0.25),
    Indicator("status", "Status", "adms:status", 0.25),
)

DATA_SERVICE_INDICATORS = (
    Indicator("title", "Title", "dct:title", 1.0),
    Indicator("keyword", "Keyword usage", "dcat:keyword", 0.5),
    Indicator("theme", "Categories", "dcat:theme", 0.5),
    Indicator("endpoint_url", "Endpoint URL", "dcat:endpointURL", 1.0),
    Indicator("endpoint_url_test", "Endpoint URL accessibility test", "dcat:endpointURL", 0.25),
    Indicator("landing_page_test", "Landing page accessibility test", "dcat:landingPage", 0.25),
    Indicator("format", "Format", "dct:format", 0.25),
    Indicator("landing_page", "Landing page", "dcat:landingPage", 0.25),
    Indicator("format_vocabulary", "Format from vocabulary", "dct:format", 0.25),
    Indicator("conforms_to", "Conforms To", "dct:conformsTo", 0.5),
    Indicator("endpoint_description", "Endpoint description", "dcat:endpointDescription", 0.5),
    Indicator("serves_dataset", "Serves dataset", "dcat:servesDataset", 0.5),
    Indicator("publisher", "Publisher", "dct:publisher", 0.5),
    Indicator("license", "License information", "dct:license", 0.25),
    Indicator("license_vocabulary", "License vocabulary", "dct:license", 0.25),
    Indicator("description", "Description", "dct:description", 0.25),
    Indicator("access_rights", "Access rights", "dct:accessRights", 0.25),
    Indicator("documentation", "Documentation", "foaf:page", 0.25),
)

CLASSES = {
    "dataset": DATASET_INDICATORS,
    "distribution": DISTRIBUTION_INDICATORS,
    "data service": DATA_SERVICE_INDICATORS,
}

# Basis of an accessibility test.
BASIS_CHECKER = "link checker of the portal"
BASIS_PORTAL_PAGE = "page of the dataset on the portal"
BASIS_NO_CHECK = "no check"
BASIS_INVALID = "invalid address"
BASIS_ABSENT = "no address"

# Origin of an embedded data service.
ORIGIN_ADDRESS = "access-service address"
ORIGIN_PORTAL_SERVICE = "data service of the portal"
ORIGIN_DATASTORE = "DataStore of the portal"
ORIGINS = (ORIGIN_ADDRESS, ORIGIN_PORTAL_SERVICE, ORIGIN_DATASTORE)


@dataclass(frozen=True)
class Reference:
    """Vocabularies and lists of the indicators of vocabulary use."""

    file_types: frozenset          # codes of the EU file-type vocabulary, upper case
    synonyms: dict                 # value of a format (upper case) -> code, as converted by the export
    machine_readable: frozenset    # codes marked machine-readable by data.europa.eu
    non_proprietary: frozenset     # codes marked non-proprietary by data.europa.eu
    licences: frozenset            # addresses of the concepts of the EU licence vocabulary
    access_rights: frozenset       # addresses of the concepts of the EU access-right vocabulary
    media_types: frozenset         # type/subtype of the IANA register, lower case


@dataclass(frozen=True)
class Options:
    """Rules of the mapping that the reviewer may set (criteria/mqa_mapping.md)."""

    embedded_services: bool = True        # (zeta1) an access-service address written alone is a data service with score 0
    described_services: bool = True       # (zeta2) the data services that the export describes (portal, DataStore)
    access_url_fallback: bool = True      # (beta2) the field url is the access URL when both addresses are empty
    portal_page_accessible: bool = True   # (delta1 b) the page of the dataset on the portal counts as accessible
    blank_is_set: bool = True             # (beta2) a value of spaces only counts as set
    format_synonyms: bool = True          # (beta3) the conversions of formats made by the export


@dataclass(frozen=True)
class EntityResult:
    """Result of one dataset, distribution or data service."""

    key: str
    indicators: dict
    score: float
    basis: dict = field(default_factory=dict)   # basis of each accessibility test
    format_kind: str = ""                        # code, text, media type or none (distributions)
    format_value: str = ""
    origin: str = ""                             # origin of a data service (ORIGINS)


@dataclass(frozen=True)
class RecordResult:
    """Result of one record of the catalogue, scored as a dataset."""

    record_id: str
    name: str
    kind: str
    title: str
    dataset: EntityResult
    distributions: tuple
    services: tuple
    distribution_mean: float | None
    service_mean: float | None
    final: float
    band: str
    excluded: bool


# Reference lists

def default_reference_paths() -> tuple:
    """Folder of the reference lists and file of the format conversions, in the repository or in the skill."""
    here = Path(__file__).resolve().parent
    repository = here.parent
    if (repository / "data" / "reference").is_dir():
        return repository / "data" / "reference", repository / "criteria" / FORMAT_MAPPING_FILE
    folder = here.parent / "references"
    return folder, folder / FORMAT_MAPPING_FILE


def read_column(path: Path, column: str) -> list:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return [row[column] for row in csv.DictReader(handle) if row.get(column, "").strip()]


def load_reference(folder: Path | None = None, format_mapping: Path | None = None) -> Reference:
    """Reads the reference lists; FileNotFoundError names a missing list."""
    default_folder, default_mapping = default_reference_paths()
    folder = Path(folder) if folder else default_folder
    format_mapping = Path(format_mapping) if format_mapping else default_mapping
    missing = [name for name in REFERENCE_FILES.values() if not (folder / name).is_file()]
    if not format_mapping.is_file():
        missing.append(str(format_mapping))
    if missing:
        raise FileNotFoundError("reference lists missing in " + str(folder) + ": " + ", ".join(missing))
    with open(format_mapping, encoding="utf-8-sig", newline="") as handle:
        synonyms = {row["value"].strip().upper(): row["export"].strip().upper()
                    for row in csv.DictReader(handle) if row["kind"] == "synonym"}
    return Reference(
        file_types=frozenset(code.strip().upper() for code in read_column(folder / REFERENCE_FILES["file_types"], "code")),
        synonyms=synonyms,
        machine_readable=frozenset(c.strip().upper() for c in read_column(folder / REFERENCE_FILES["machine_readable"], "code")),
        non_proprietary=frozenset(c.strip().upper() for c in read_column(folder / REFERENCE_FILES["non_proprietary"], "code")),
        licences=frozenset(u.strip() for u in read_column(folder / REFERENCE_FILES["licences"], "uri")),
        access_rights=frozenset(u.strip() for u in read_column(folder / REFERENCE_FILES["access_rights"], "uri")),
        media_types=frozenset(m.strip().lower() for m in read_column(folder / REFERENCE_FILES["media_types"], "media_type")),
    )


# Mapping of a record to the properties of the export

def has_text(value, options: Options) -> bool:
    """A text property is written when it is not empty; a value of spaces only counts as set when the option says so."""
    if not isinstance(value, str) or value == "":
        return False
    return True if options.blank_is_set else bool(value.strip())


def text_written(item: dict, field: str, options: Options) -> bool:
    """A text property of a distribution is written when the field holds a value, or when its translations exist: the
    export then writes every language, also as empty text (for example ""@el and ""@en), and the property is set."""
    if has_text(item.get(field), options):
        return True
    translations = item.get(field + "_translated")
    return isinstance(translations, dict) and len(translations) > 0


def filled(value) -> bool:
    """A structure is written when at least one of its values is not empty."""
    if isinstance(value, list):
        return any(filled(item) for item in value)
    if isinstance(value, dict):
        return any(filled(item) for item in value.values())
    if value is None:
        return False
    return str(value).strip() != ""


def publisher_written(record: dict) -> bool:
    """The publisher field when it holds a value; the organisation when the field is absent or an empty list."""
    value = record.get("publisher")
    if value in (None, "", []):
        organisation = record.get("organization") or {}
        return bool(organisation.get("id") or organisation.get("name") or record.get("owner_org"))
    return filled(value)


def valid_url(value) -> bool:
    """An absolute address with the scheme http, https or ftp, a host, and no character that an address may not hold."""
    if not isinstance(value, str):
        return False
    text = value.strip()
    if not text or any(character in URL_FORBIDDEN for character in text):
        return False
    parts = urlsplit(text)
    return parts.scheme.lower() in URL_SCHEMES and bool(parts.netloc)


def exported_format(resource: dict, reference: Reference, options: Options) -> tuple:
    """How the export writes the format: (kind, value) with kind code, text, media type or none."""
    raw = resource.get("format")
    raw = raw.strip() if isinstance(raw, str) else ""
    if not raw:
        return "none", ""
    key = raw.upper()
    if key.startswith("."):
        key = key[1:]
    if options.format_synonyms and key in reference.synonyms:
        return "code", reference.synonyms[key]
    if key in reference.file_types:
        return "code", key
    mimetype = resource.get("mimetype")
    if MEDIA_TYPE_TEXT.match(raw) and not (isinstance(mimetype, str) and mimetype.strip()):
        return "media type", raw.lower()
    return "text", raw


def exported_media_type(resource: dict, format_kind: str, format_value: str) -> str:
    """Type/subtype of dcat:mediaType: the mimetype field, or a media type written in the format field."""
    mimetype = resource.get("mimetype")
    mimetype = mimetype.strip() if isinstance(mimetype, str) else ""
    if mimetype:
        if mimetype.startswith(IANA_PREFIX):
            return mimetype[len(IANA_PREFIX):].lower()
        return mimetype.lower()
    if format_kind == "media type":
        return format_value
    return ""


def exported_access_url(resource: dict, options: Options):
    """dcat:accessURL as the export writes it: access_url when not empty; the field url when access_url and
    download_url are both empty (correction of 2026-11-30); otherwise none."""
    access = resource.get("access_url")
    if isinstance(access, str) and access.strip():
        return access
    download = resource.get("download_url")
    if not options.access_url_fallback or (isinstance(download, str) and download.strip()):
        return None
    url = resource.get("url")
    return url if isinstance(url, str) and url.strip() else None


def accessibility(address, resource: dict, options: Options) -> tuple:
    """Result of the HTTP 2xx test of an address and its basis (rule delta of the MQA card)."""
    if not isinstance(address, str) or not address.strip():
        return False, BASIS_ABSENT
    text = address.strip()
    if not valid_url(text):
        return False, BASIS_INVALID
    if options.portal_page_accessible and PORTAL_DATASET_PAGE.match(text):
        return True, BASIS_PORTAL_PAGE
    url = resource.get("url")
    archiver = resource.get("archiver") or {}
    if isinstance(url, str) and text == url.strip() and archiver.get("is_broken") in (True, False):
        return archiver["is_broken"] is False, BASIS_CHECKER
    return False, BASIS_NO_CHECK


def score(indicators: dict, definitions: tuple) -> float:
    return sum(item.weight for item in definitions if indicators.get(item.key))


def band(value: float) -> str:
    for lower, name in BANDS:
        if value >= lower:
            return name
    return BANDS[-1][1]


def is_bundle(resource: dict) -> bool:
    """The automatic ZIP bundle of the portal, which the export does not write."""
    return bool(resource.get("downloadall_datapackage_hash"))


def is_deprecated(resource: dict) -> bool:
    status = resource.get("status")
    return isinstance(status, str) and status.strip() in DEPRECATED_STATUS


def in_datastore(resource: dict) -> bool:
    """A resource whose data are held in the DataStore of the portal (datastore_active)."""
    return resource.get("datastore_active") is True


def has_hvd_category(record: dict) -> bool:
    """A dataset with a high-value category (hvd_category): the export then adds licence and documentation to the data
    services that it describes for the dataset."""
    return filled(record.get("hvd_category"))


def service_addresses(resource: dict) -> list:
    """The access-service addresses of a resource that the export writes: the non-empty ones, in order, once each."""
    found = []
    for service in resource.get("access_services") or []:
        uri = service.get("uri") if isinstance(service, dict) else None
        if isinstance(uri, str) and uri.strip() and uri.strip() not in found:
            found.append(uri.strip())
    return found


def portal_data_service(address: str, data_services: dict | None):
    """The record of the data service of the portal that an address names (https://data.gov.gr/data-service/<name>),
    when that record is given; otherwise None."""
    found = PORTAL_DATA_SERVICE.match(address)
    if not found or not data_services:
        return None
    return data_services.get(found.group(1))


def as_list(value) -> list:
    return value if isinstance(value, list) else [value]


def assess_dataset_node(record: dict, reference: Reference, options: Options) -> EntityResult:
    access_rights = record.get("access_rights")
    access_rights = access_rights.strip() if isinstance(access_rights, str) else ""
    indicators = {
        "title": has_text(record.get("title"), options),
        "description": has_text(record.get("notes"), options),
        "keyword": filled([tag.get("name") if isinstance(tag, dict) else tag for tag in record.get("tags") or []]),
        "theme": filled(record.get("theme")),
        "spatial": filled(record.get("spatial_coverage")),
        "temporal": filled(record.get("temporal_coverage")),
        "modified": True,
        "issued": True,
        "relation": False,
        "legislation": filled(record.get("applicable_legislation")),
        "identifier": True,
        "landing_page": True,
        "adms_identifier": False,
        "publisher": publisher_written(record),
        "contact_point": filled(record.get("contact")),
        "access_rights_vocabulary": access_rights in reference.access_rights,
        "access_rights": bool(access_rights),
        "provenance": False,
    }
    return EntityResult(str(record.get("name") or ""), indicators, score(indicators, DATASET_INDICATORS))


def assess_distribution(resource: dict, reference: Reference, options: Options) -> EntityResult:
    kind, value = exported_format(resource, reference, options)
    media = exported_media_type(resource, kind, value)
    access_url = exported_access_url(resource, options)
    download_url = resource.get("download_url")
    access_test, access_basis = accessibility(access_url, resource, options)
    download_test, download_basis = accessibility(download_url, resource, options)
    licence = resource.get("license")
    licence = licence.strip() if isinstance(licence, str) else ""
    size = resource.get("size")
    indicators = {
        "description": text_written(resource, "description", options),
        "title": text_written(resource, "name", options),
        "issued": True,
        "modified": True,
        "access_url": valid_url(access_url),
        "format": kind in ("code", "text"),
        "access_url_test": access_test,
        "download_url": valid_url(download_url),
        "download_url_test": download_test,
        "media_type": bool(media),
        "byte_size": size not in (None, 0, "", "0"),
        "format_vocabulary": kind == "code",
        "non_proprietary": kind == "code" and value in reference.non_proprietary,
        "machine_readable": kind == "code" and value in reference.machine_readable,
        "media_type_vocabulary": bool(media) and media in reference.media_types,
        "license": has_text(resource.get("license"), options),
        "license_vocabulary": licence in reference.licences,
        "rights": has_text(resource.get("rights"), options),
        "documentation": False,
        "status": False,
    }
    return EntityResult(
        str(resource.get("id") or ""),
        indicators,
        score(indicators, DISTRIBUTION_INDICATORS),
        basis={"access_url_test": access_basis, "download_url_test": download_basis},
        format_kind=kind,
        format_value=value,
    )


def assess_embedded_service(address: str) -> EntityResult:
    """An access service of which the export writes only the address: no property, so score 0 (rule zeta1)."""
    indicators = {item.key: False for item in DATA_SERVICE_INDICATORS}
    return EntityResult(address, indicators, 0.0, origin=ORIGIN_ADDRESS)


def assess_described_service(key: str, origin: str, written: dict, record: dict, resource: dict, reference: Reference,
                             options: Options, documentation: bool) -> EntityResult:
    """A data service that the export describes (rule zeta2): title, description and endpoint address as `written`
    says; licence and documentation as well when the dataset has a high-value category. A snapshot holds no check of
    the endpoint, so its test scores 0, counted apart (rule delta1)."""
    hvd = has_hvd_category(record)
    licence = resource.get("license")
    licence = licence.strip() if isinstance(licence, str) else ""
    indicators = {item.key: False for item in DATA_SERVICE_INDICATORS}
    indicators.update({
        "title": bool(written.get("title")),
        "description": bool(written.get("description")),
        "endpoint_url": bool(written.get("endpoint_url")),
        "license": hvd and has_text(resource.get("license"), options),
        "license_vocabulary": hvd and licence in reference.licences,
        "documentation": hvd and documentation,
    })
    return EntityResult(key, indicators, score(indicators, DATA_SERVICE_INDICATORS),
                        basis={"endpoint_url_test": BASIS_NO_CHECK}, origin=origin)


def assess_portal_service(record: dict, resource: dict, service: dict, reference: Reference,
                          options: Options) -> EntityResult:
    """The data service of the portal that an access-service address names, as the export describes it for the
    distribution: its title, description and endpoint addresses; licence and documentation for a high-value dataset."""
    written = {
        "title": has_text(service.get("title"), options),
        "description": has_text(service.get("notes"), options),
        "endpoint_url": any(valid_url(item) for item in as_list(service.get("endpoint_url"))),
    }
    key = SERVICE_NODE.format(record.get("id"), resource.get("id"))
    return assess_described_service(key, ORIGIN_PORTAL_SERVICE, written, record, resource, reference, options,
                                    documentation=filled(service.get("documentation")))


def assess_datastore_service(record: dict, resource: dict, reference: Reference, options: Options) -> EntityResult:
    """The API datastore_search of a resource held in the DataStore, as the export describes it: title, description and
    endpoint address always; licence and documentation (the guide of the portal and the documentation of the DataStore
    API) for a high-value dataset."""
    written = {"title": True, "description": True, "endpoint_url": True}
    key = SERVICE_NODE.format(record.get("id"), resource.get("id"))
    return assess_described_service(key, ORIGIN_DATASTORE, written, record, resource, reference, options,
                                    documentation=True)


def record_services(record: dict, kept: list, reference: Reference, options: Options,
                      data_services: dict | None) -> tuple:
    """The data services that the export writes for the distributions of a record.

    An access-service address that names a data service of the portal is written as that data service, described;
    any other address is written alone. A resource of the DataStore without an access-service address has the API of
    the DataStore as its data service."""
    described, addresses = [], []
    for item in kept:
        own = service_addresses(item)
        for address in own:
            service = portal_data_service(address, data_services) if options.described_services else None
            if service is not None:
                described.append(assess_portal_service(record, item, service, reference, options))
            elif options.embedded_services and address not in addresses:
                addresses.append(address)
        if not own and options.described_services and in_datastore(item):
            described.append(assess_datastore_service(record, item, reference, options))
    return tuple(described + [assess_embedded_service(address) for address in addresses])


def mean(values: list) -> float | None:
    return sum(values) / len(values) if values else None


def assess_record(record: dict, reference: Reference, options: Options | None = None,
                  data_services: dict | None = None) -> RecordResult:
    """MQA of one record of the catalogue (dataset, data service or decision), scored as a dataset.

    `data_services` maps the name of every data service of the portal to its record (the records of type data-service
    of the catalogue); without it an address of a data service of the portal counts as an address written alone."""
    options = options or Options()
    dataset = assess_dataset_node(record, reference, options)
    resources = [item for item in record.get("resources") or [] if isinstance(item, dict) and not is_bundle(item)]
    kept = [item for item in resources if not is_deprecated(item)]
    distributions = tuple(assess_distribution(item, reference, options) for item in kept)
    services = record_services(record, kept, reference, options, data_services)
    distribution_mean = mean([item.score for item in distributions])
    service_mean = mean([item.score for item in services])
    groups = [dataset.score] + [value for value in (distribution_mean, service_mean) if value is not None]
    final = sum(groups) / len(groups)
    return RecordResult(
        record_id=str(record.get("id") or ""),
        name=str(record.get("name") or ""),
        kind=str(record.get("type") or "dataset"),
        title=str(record.get("title") or ""),
        dataset=dataset,
        distributions=distributions,
        services=services,
        distribution_mean=distribution_mean,
        service_mean=service_mean,
        final=final,
        band=band(final),
        excluded=bool(resources) and not kept,
    )


def data_services_of(records: list) -> dict:
    """Name -> record of the data services of the portal among the records of a catalogue."""
    return {str(item.get("name")): item for item in records
            if isinstance(item, dict) and item.get("type") == "data-service" and item.get("name")}


def assess_catalogue(records: list, reference: Reference, options: Options | None = None) -> list:
    """MQA of every record of a catalogue, with the data services of the portal found in the same catalogue."""
    services = data_services_of(records)
    return [assess_record(record, reference, options, services) for record in records]


# Catalogue

def summarise(results: list) -> dict:
    """Catalogue score, bands, scores by kind of record, coverage of every indicator and bases of the tests."""
    counted = [item for item in results if not item.excluded]
    bands = {name: 0 for _, name in BANDS}
    kinds = {}
    for item in counted:
        bands[item.band] += 1
        kinds.setdefault(item.kind, []).append(item.final)
    datasets = [item.dataset for item in counted]
    distributions = [entity for item in counted for entity in item.distributions]
    services = [entity for item in counted for entity in item.services]

    def coverage(entities, definitions):
        total = len(entities)
        return {
            item.key: {"label": item.label, "weight": item.weight, "met": sum(1 for e in entities if e.indicators.get(item.key)),
                       "total": total}
            for item in definitions
        }

    def tests(entities):
        bases = {}
        for entity in entities:
            for test, basis in entity.basis.items():
                bases.setdefault(test, {}).setdefault(basis, 0)
                bases[test][basis] += 1
        return bases

    origins = {origin: {"services": 0, "records": 0} for origin in ORIGINS}
    for item in counted:
        present = set()
        for entity in item.services:
            origins[entity.origin]["services"] += 1
            present.add(entity.origin)
        for origin in present:
            origins[origin]["records"] += 1
    return {
        "records": len(results),
        "excluded": len(results) - len(counted),
        "catalogue_score": mean([item.final for item in counted]),
        "bands": bands,
        "kinds": {kind: {"records": len(values), "mean": mean(values)} for kind, values in sorted(kinds.items())},
        "dataset_mean": mean([item.score for item in datasets]),
        "distribution_mean": mean([item.score for item in distributions]),
        "distributions": len(distributions),
        "services": len(services),
        "records_with_services": sum(1 for item in counted if item.services),
        "service_origins": origins,
        "coverage": {
            "dataset": coverage(datasets, DATASET_INDICATORS),
            "distribution": coverage(distributions, DISTRIBUTION_INDICATORS),
            "data service": coverage(services, DATA_SERVICE_INDICATORS),
        },
        "test_bases": tests(distributions),
        "service_test_bases": tests(services),
    }


# Reading of records

def records_from_json(data) -> list:
    """Records held by a reply of package_show or package_search, a single record or a list of records."""
    if isinstance(data, dict) and "result" in data:
        result = data["result"]
        if isinstance(result, dict) and isinstance(result.get("results"), list):
            return result["results"]
        return [result] if isinstance(result, dict) else []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    return [data] if isinstance(data, dict) else []


def read_records(path: Path) -> list:
    """Records of a file: a catalogue snapshot (.jsonl or .jsonl.gz) or a JSON reply of the API of the portal."""
    path = Path(path)
    if path.name.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            return [json.loads(line) for line in handle if line.strip()]
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return records_from_json(json.loads(text))


def result_as_dict(result: RecordResult) -> dict:
    """Plain form of a result, for JSON output."""
    def entity(item: EntityResult) -> dict:
        data = {"key": item.key, "score": item.score, "indicators": item.indicators}
        if item.basis:
            data["tests"] = item.basis
        if item.format_kind:
            data["format"] = {"kind": item.format_kind, "value": item.format_value}
        if item.origin:
            data["origin"] = item.origin
        return data
    return {
        "id": result.record_id,
        "name": result.name,
        "kind": result.kind,
        "title": result.title,
        "final": result.final,
        "band": result.band,
        "dataset": entity(result.dataset),
        "distribution_mean": result.distribution_mean,
        "service_mean": result.service_mean,
        "distributions": [entity(item) for item in result.distributions],
        "services": [entity(item) for item in result.services],
        "excluded": result.excluded,
        "method": METHOD_URL,
    }
