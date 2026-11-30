# MQA: the indicators on the export of data.gov.gr

Status: approved by the reviewer on 2026-11-29, before any value of data.europa.eu for a single dataset was read. It details the rules (β) to (ζ) of the MQA card that the reviewer approved earlier the same day (DECISIONS.md #66). The three corrections of 2026-11-30, found by the comparison with data.europa.eu and proved on the export of the portal, were approved by the reviewer the same day (DECISIONS.md #66); the tables below follow them.

## Sources

- The methodology of data.europa.eu, https://data.europa.eu/mqa/methodology, read on 2026-11-29: 18 indicators of the dataset, 20 of the distribution and 18 of the data service; weights 1 (mandatory), 0.5 (recommended) and 0.25 (optional); each class up to 7.5; final score of a dataset = mean of the dataset score, the mean of its distributions and the mean of its embedded data services (only the groups present); catalogue score = mean of the final scores of the datasets and of the standalone data services; deprecated distributions (adms:status Deprecated) ignored; only HTTP 2xx counts as accessible; bands Sufficient 0-2.5, Good 2.5-5, Excellent 5-7.5.
- The export of the portal, read on 2026-11-29 in a browser: the export of a dataset (`https://data.gov.gr/dataset/<name>.ttl`) and the catalogue endpoint of the portal (`https://data.gov.gr/catalog.ttl`, paged, with search), each compared with the record of the same dataset in the API of the portal (`/api/3/action/package_show`). The export shows the state of 29/11; the snapshot of 2026-10-24 is measured by applying the same mapping to its records.
- Datasets read: S02, S05, S06 and S12 of the sample; for particular cases the datasets named in `mqa_format_mapping.csv` and below.
- The export read again on 2026-11-30 in a browser, for the corrections of that day: the datasets named in the section of the corrections.

## What the export writes

### Records

- The catalogue endpoint lists 23,535 items on 2026-11-29: 23,253 datasets, 130 data services and 152 decisions. All three kinds are written as `dcat:Dataset`. For S12 and for the data service `mitos` the entry of the catalogue is the same as the export of the dataset.
- The data services are written as datasets with the properties of a dataset that they have (title, description, keywords, theme, landing page, documentation, access rights, legislation, publisher, contact point); `endpointURL`, licence and format are not written. The decisions are written as datasets with their distributions.
- The automatic ZIP bundle of the portal is not written (S02: 8 resources in the snapshot, 7 distributions in the export).
- No distribution carries `adms:status`, so no distribution is deprecated.

### Dataset

| Indicator | Property | Weight | Written by the export |
| --- | --- | --- | --- |
| Title | dct:title | 1 | always |
| Description | dct:description | 1 | when `notes` is not empty; a description of spaces only is written as it is |
| Keyword usage | dcat:keyword | 0.5 | the tags |
| Categories | dcat:theme | 0.5 | the themes |
| Geo search | dct:spatial | 0.5 | `spatial_coverage` with at least one value |
| Temporal coverage | dct:temporal | 0.5 | `temporal_coverage` (start, end or both) |
| Modification date | dct:modified | 0.25 | always |
| Date of issue | dct:issued | 0.25 | always |
| Related resource | dct:relation | 0.25 | never |
| Applicable legislation | dcatap:applicableLegislation | 0.25 | every value, as an address or as text |
| Identifier | dct:identifier | 0.25 | always (the name or the internal identifier of the portal) |
| Landing page | dcat:landingPage | 0.25 | always: `landing_page`, otherwise the page of the dataset on the portal |
| Identifier | adms:identifier | 0.25 | never |
| Publisher | dct:publisher | 0.5 | the field `publisher` when it holds a value; the organisation when the field is absent; nothing when the field holds only empty values |
| Contact point | dcat:contactPoint | 0.5 | `contact` with at least one value |
| Access rights vocabulary | dct:accessRights | 0.25 | `access_rights` (a concept of the EU access-right vocabulary) |
| Access rights | dct:accessRights | 0.25 | `access_rights` when not empty |
| Provenance | dct:provenance | 0.25 | never |

### Distribution

| Indicator | Property | Weight | Written by the export |
| --- | --- | --- | --- |
| Description | dct:description | 0.5 | `description` when not empty, or its translations (`description_translated`): the export then writes every language, also as empty text (`""@el`, `""@en`) |
| Title | dct:title | 0.25 | `name` when not empty, or its translations (`name_translated`), also as empty text |
| Date of issue | dct:issued | 0.25 | always |
| Modification date | dct:modified | 0.25 | always |
| Access URL | dcat:accessURL | 1 | `access_url` when not empty, as it is, also when it is not a valid address; when `access_url` and `download_url` are both empty, the field `url`; otherwise none |
| Format | dct:format | 0.5 | see below |
| Access URL accessibility test | dcat:accessURL | 0.25 | (the result of a request) |
| Download URL | dcat:downloadURL | 0.25 | `download_url` when not empty, as it is |
| Download URL accessibility test | dcat:downloadURL | 0.25 | (the result of a request) |
| Media type | dcat:mediaType | 0.25 | `mimetype` (an IANA address); a media type written in `format` when `mimetype` is empty |
| File size | dcat:byteSize | 0.25 | `size` when not 0 (also the placeholder value 1) |
| Format from vocabulary | dct:format | 0.5 | dct:format is an address of the EU file-type vocabulary |
| Non-proprietary | dct:format | 0.5 | (the code of the format in the list of data.europa.eu) |
| Machine readable | dct:format | 0.5 | (the code of the format in the list of data.europa.eu) |
| Media type from vocabulary | dcat:mediaType | 0.25 | (the type in the IANA register) |
| License information | dct:license | 0.5 | `license` when not empty |
| License vocabulary | dct:license | 0.5 | (the licence is a concept of the EU licence vocabulary) |
| Rights | dct:rights | 0.25 | `rights` when not empty |
| Documentation | foaf:page | 0.25 | never |
| Status | adms:status | 0.25 | never |

### Format

- A value that is a code of the EU file-type vocabulary, without regard to case and without a leading dot, is written as the address of the code (`GeoJSON`, `.csv`).
- Eight further values are converted (`mqa_format_mapping.csv`, kind `synonym`): `WMS` to WMS_SRVC, `WFS` to WFS_SRVC, `SHAPE-ZIP` and `shp zip` to SHP, `TIF` to TIFF, `GZ` to GZIP, `MD` to MARKDOWN, `GeoPackage` to GPKG. The English labels of the vocabulary are not used in general: `Esri REST`, the label of REST, is written as text.
- Any other value is written as text (`ASHX`, `URL`, `PHP`, `Unknown`, `csw`).
- A media type written in `format` (`application/vnd.rar`) is written as `dcat:mediaType` when the resource has no `mimetype`, and as text in `dct:format` when it has one.
- An empty format is not written.

### Data services of the distributions

- The field `access_services` of a resource holds only an address (`uri`). An empty address is not written.
- An address that names a data service of the portal (`https://data.gov.gr/data-service/<name>`, also on `new.data.gov.gr`) is written as a `dcat:DataService` with the address `https://data.gov.gr/dataset/<id>/resource/<id>/access-service`, described from the record of that data service: title, description and endpoint addresses. Its keywords, access rights, landing page, format and publisher are not written.
- Any other address is written alone, `dcat:accessService <address>`, without any description, also when the resource is held in the DataStore.
- A resource held in the DataStore of the portal (`datastore_active`) without an access-service address has a `dcat:DataService` for the API of the DataStore: title, description and the endpoint `https://data.gov.gr/api/action/datastore_search?resource_id=<id>&limit=5`.
- For a dataset with a high-value category (`hvd_category`), the data services described by the export also carry licence, rights and documentation (`foaf:page`): for the DataStore, the guide of the portal and the documentation of the DataStore API of CKAN; for a data service of the portal, its own documentation. A dataset with the legislation of the high-value datasets but without a high-value category has none of the three.

| Indicator | Property | Weight | Written for a data service described by the export |
| --- | --- | --- | --- |
| Title | dct:title | 1 | always |
| Keyword usage | dcat:keyword | 0.5 | never |
| Categories | dcat:theme | 0.5 | never |
| Endpoint URL | dcat:endpointURL | 1 | always (the DataStore API, or the endpoints of the data service of the portal) |
| Endpoint URL accessibility test | dcat:endpointURL | 0.25 | (the result of a request) |
| Landing page accessibility test | dcat:landingPage | 0.25 | (no landing page) |
| Format | dct:format | 0.25 | never |
| Landing page | dcat:landingPage | 0.25 | never |
| Format from vocabulary | dct:format | 0.25 | never |
| Conforms To | dct:conformsTo | 0.5 | never |
| Endpoint description | dcat:endpointDescription | 0.5 | never |
| Serves dataset | dcat:servesDataset | 0.5 | never |
| Publisher | dct:publisher | 0.5 | never |
| License information | dct:license | 0.25 | for a dataset with a high-value category |
| License vocabulary | dct:license | 0.25 | (the licence is a concept of the EU licence vocabulary) |
| Description | dct:description | 0.25 | always (for a data service of the portal, its description when not empty) |
| Access rights | dct:accessRights | 0.25 | never |
| Documentation | foaf:page | 0.25 | for a dataset with a high-value category |

### Addresses and the link checker of the portal

- An address with spaces, without a scheme (`data.gov.gr/el/dataset/...`) or with characters that an address may not hold is written as it is, so the export holds an invalid address.
- The link checker of the portal (`archiver`) tests the field `url` of a resource. The export writes `access_url` and `download_url`, which often differ from `url`: in the uploaded files they point to the page of the dataset on the portal (finding 15 of the project).
- Of 40 pages of datasets drawn at random (seed 20261129) among the access addresses that point to the page of their dataset, 39 answered HTTP 200 and one HTTP 404, a dataset no longer on the portal (request HEAD, 2026-11-29).

## Rules approved on 2026-11-29

- (β1) The 22,993 records of 2026-10-24 (22,805 datasets, 127 data services, 61 decisions) are scored as datasets, as the export writes them, and the results are given for each kind.
- (β2) Each indicator follows the tables above. A structure counts when at least one of its values is not empty; a value of spaces only counts as set, since the export writes it.
- (β3) The format follows the conversion above. The values that were not read in the export count as text.
- (ζ1) An access service with an address counts as an embedded data service of the dataset without any property, so with score 0 (the range of `dcat:accessService` is `dcat:DataService`). There are no standalone data services in the export.
- (δ1) An accessibility test passes when the address is valid and (a) it is the field `url` and the link checker of the portal found it working, or (b) it is the page of the dataset on the portal. Any other address has no check and scores 0, counted apart. An invalid address fails both the address and the accessibility test.
- (ε1) The licence vocabulary is the EU licence vocabulary, the access-right vocabulary the EU access-right vocabulary, the register of media types the IANA register; with the lists of data.europa.eu of non-proprietary and machine-readable formats, they are stored in `data/reference` with their source, date and SHA-256.

## Corrections of 2026-11-30, approved by the reviewer the same day

Found by the comparison with data.europa.eu, after the scores of 2026-11-29 were frozen (SHA-256 in the project log), and proved on the export of the portal. The tables above follow the three corrections. The scores of 2026-11-29 remain recorded by their SHA-256; the scores after the corrections are recorded the same way.

Rule (ζ1) was kept by the reviewer on 2026-11-30 for the addresses written alone, although data.europa.eu does not count them as data services: the export writes the same address, and only the reading of data.europa.eu differs (DECISIONS.md #66).

### 1. Empty text of the distributions

A distribution whose description or title is empty but whose translations exist is written with empty text in every language, so the property is set.

- `olohmerh-peran-toy-taktikoy-wrarioy-leitoyrgia-nosokomeiwn-ioylios-2017`: `description` empty, `description_translated` with empty Greek and English; the export writes `dct:description ""@el, ""@en`.
- `proslhpseis-proswpikoy`: `name` empty, `name_translated` with empty Greek and English; the export writes `dct:title ""@el, ""@en`.
- `prisons-occupancy`: `description` empty and `description_translated` empty; the export writes no `dct:description`.

### 2. Data services described by the export, rule (ζ2)

(ζ2) A data service that the export describes counts as an embedded data service of the dataset with the properties of the table above: the data service of the portal that an access-service address names, and the API of the DataStore for a resource held in it without an access-service address. A snapshot holds no check of the endpoint, so its test scores 0, counted apart (δ1). Rule (ζ1) applies to the addresses written alone.

- `diacheirisi-stoicheion-paragogis-nopoy-galaktos` (S07, with a high-value category), a resource of the DataStore: `dcat:DataService` with title, description, endpoint `datastore_search`, licence, rights and two `foaf:page`.
- `eisagwges-proiontwn-aloyminioy-2018` (no high-value category), a resource of the DataStore: title, description and endpoint only.
- `katagrafi-synolon-dedomenon-dimoy-agioy-vasileioy` (legislation of the high-value datasets, no high-value category), three resources of the DataStore: three data services with title, description and endpoint only.
- `cityofathens-23677748-7c0f-4dc8-9465-b0a9bed131df` (with a high-value category), an address of the data service `cityofathens-ds-415dd022213b`: title, description and endpoints of that data service, licence, rights and its documentation; no access rights although the data service has them.
- `cityofathens-57a5ee14-3021-4673-bc27-6e0b4ccf8821` (no high-value category), the same data service: title, description and endpoints only.
- `metadedomena-epistimonikis-paragogis-e-i-e-apothetirio-ilios`, an address on `new.data.gov.gr` of a data service with keywords, landing page, format and publisher: title, description and endpoint only.
- `https-www-nafpaktos-gr-el-contact`, two resources of the DataStore with an address outside the portal: the address written alone, no data service of the DataStore.

### 3. The field url as access URL

When `access_url` and `download_url` of a resource are both empty, the export writes the field `url` as `dcat:accessURL`; when `download_url` is not empty, it writes no access URL.

- `arxeio-e3ata3ioy-gymnasioy-karpenhsioy`: `access_url` and `download_url` empty; the export writes `dcat:accessURL` with the address of the uploaded file (`url`), which the link checker of the portal tests.

## Numbers of the snapshot of 2026-10-24

Computed with code on `data/raw/catalog_2026-10-24.jsonl.gz`.

| What | Number |
| --- | --- |
| Records: datasets / data services / decisions | 22,805 / 127 / 61 |
| Publisher, all records: from the field / from the organisation / none (only empty values) | 8,223 / 14,145 / 625 |
| Contact point, all records / contact with only empty values | 7,708 / 529 |
| Description, all records: spaces only / empty | 711 / 8 |
| Landing page from the field, all records (the others: the page of the portal) | 2,392 |
| Distributions of the datasets (without the 12,536 ZIP bundles) | 86,782 |
| Field `access_services` / with an address | 3,557 / 589 distributions, 410 datasets |
| Access-service addresses, all records: of a data service of the portal / written alone | 331 (331 records) / 267 (79 records) |
| Resources of the DataStore, all records / with an access-service address / with a data service of the DataStore | 1,689 / 46 / 1,643 (1,140 records) |
| Data services of the DataStore: dataset with a high-value category / without | 514 / 1,129 |
| Resources with `access_url` and `download_url` empty and `url` set, all records | 2,481 (243 records) |
| Access address of the distributions of the datasets: page of the dataset / tested by the checker / no check / invalid / absent | 13,567 / 59,228 / 8,963 / 313 / 4,711 |
| Download address: page of the dataset / tested by the checker / no check / invalid / absent | 13,543 / 66,310 / 3,254 / 374 / 3,301 |
| Invalid access addresses: spaces / no scheme / other | 248 / 57 / 8 |
| Format of the distributions of the datasets: code / converted / text / media type / none | 66,514 / 16,474 / 945 / 16 / 2,833 |
| Converted: WMS / SHAPE-ZIP / WFS / TIF / SHP ZIP / GZ / GEOPACKAGE / MD | 11,954 / 4,307 / 125 / 60 / 19 / 6 / 2 / 1 |
| Size: the placeholder 1 / 0 / absent | 53,679 / 7 / 12,213 |
