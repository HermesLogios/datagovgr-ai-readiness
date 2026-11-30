# Reference lists

Controlled vocabularies and other reference lists used by the checks, stored so that the checks can be repeated even if the sources change. Each file names its source and the date of retrieval.

| File | Content | Source | Retrieved |
| --- | --- | --- | --- |
| `eu_file_type.csv` | The EU file-type vocabulary of the Publications Office (233 concepts): code, English label and URI | https://data.europa.eu/api/hub/search/vocabularies/file-type (the copy used by the Metadata Quality Assessment of data.europa.eu); authority table http://publications.europa.eu/resource/authority/file-type | 2026-11-01 |
| `eu_licence.csv` | The EU licence vocabulary of the Publications Office (175 concepts): code and URI; the deprecated concepts are kept, since a deprecated concept such as `CC_BY_1_0` is still a concept of the vocabulary | http://publications.europa.eu/resource/authority/licence (RDF/XML) | 2026-11-29 |
| `eu_access_right.csv` | The EU access-right vocabulary of the Publications Office (7 concepts): code and URI | http://publications.europa.eu/resource/authority/access-right (RDF/XML) | 2026-11-29 |
| `iana_media_types.csv` | The register of media types of IANA (2,389 types): type/subtype and register | https://www.iana.org/assignments/media-types/media-types.xml | 2026-11-29 |
| `mqa_machine_readable.csv` | The formats that the Metadata Quality Assessment of data.europa.eu counts as machine-readable (21 codes of the EU file-type vocabulary) | https://gitlab.com/dataeuropa/vocabularies, file `piveau-machine-readable-format.rdf` at commit `26e51fb388f80a16beaf7b4e73c87fbef1472e6e` | 2026-11-29 |
| `mqa_non_proprietary.csv` | The formats that the Metadata Quality Assessment of data.europa.eu counts as non-proprietary (29 codes of the EU file-type vocabulary) | https://gitlab.com/dataeuropa/vocabularies, file `piveau-non-proprietary-format.rdf` at the same commit | 2026-11-29 |
| `mqa_reference_manifest.csv` | For each of the five lists of 2026-11-29: the source, the date, the SHA-256 of the downloaded source and the number of rows | written by `scripts/20_mqa_reference.py` | 2026-11-29 |

The five lists of 2026-11-29 serve the Metadata Quality Assessment (MQA) of `scripts/21_mqa.py` (`DECISIONS.md` #66) and are written by `scripts/20_mqa_reference.py`, which stops if the SHA-256 or the number of codes of the two lists of data.europa.eu differs from the expected values. `outputs/mqa_2026-10-24/summary.md` prints the SHA-256 of every list that the scores used.

SHA-256 of the stored files:

| File | SHA-256 |
| --- | --- |
| `eu_licence.csv` | `44bed34b0b768cea1fa42f1b23af2fc9896c44c51e5b35c82688d14eba4127af` |
| `eu_access_right.csv` | `9093696eedc3cc8155cfa86f53252a408a6b13767307f367d50e4b1399984ee7` |
| `iana_media_types.csv` | `878200933b3e197dbb81dd0cf0f3527878470b191c38c239df49160895c6ce5a` |
| `mqa_machine_readable.csv` | `b14dba4717db229501be8b6a1c28480f0a96eeb0712c7ca4d012c3e67b272c69` |
| `mqa_non_proprietary.csv` | `e315d5449aa2963e04ef3834838428c5bea6329a1e7b37a5638d98c94c5e8adb` |

The theme and frequency vocabularies are not stored: the portal gives these properties as URIs of the EU data-theme and frequency vocabularies, and the checks test the URI prefix. The 25 frequency codes and the 13 theme codes present in the snapshot of 2026-10-24 were verified against the vocabularies on 2026-11-01.
