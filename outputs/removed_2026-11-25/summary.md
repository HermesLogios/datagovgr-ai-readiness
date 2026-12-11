# Datasets removed between the snapshots of 2026-10-24 and 2026-11-25

A dataset is removed when its identifier, present in `catalog_2026-10-24.jsonl.gz`, is held by no record of `catalog_2026-11-25.jsonl.gz`, of any type (`DECISIONS.md` #63). Every removed dataset is described from the metadata of the first snapshot only. Its traces on the second snapshot: a, a new record with the same title and organisation; b, another record with the same page name; c, another record of the same organisation with the address of one of its resources, new or already on the first snapshot; d, a dataset with the same title and organisation on the first snapshot that is still on the portal; e, how many datasets the organisation and the harvest source lost. For the traces, a renamed organisation counts as its new name (ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ → Υπουργείο Εθνικής Οικονομίας και Οικονομικών). The proposed reason is the first that applies: 1, back on the portal; 2, published again under a new identifier (a, b, or c with a new record); 3, duplicate removed (d, or c with a record already on the first snapshot); 4, left the harvest source (harvested, no trace); 5, cleared by the organisation (no trace, at least 3 datasets of the organisation removed); 6, withdrawn alone. Reasons 1 to 3 rest on evidence, reasons 4 to 6 are conjectures. The reasons are proposals until the review.

## Counts

| Records | Count |
| --- | ---: |
| datasets in the first snapshot (2026-10-24) | 22,805 |
| datasets in the second snapshot (2026-11-25) | 23,157 |
| removed: datasets of the first snapshot that the second does not hold as any record | 54 |
| datasets of the first snapshot that the second holds as another type of record | 0 |
| new records of the second snapshot: datasets · decisions · data services | 406 · 94 · 3 |

## Reasons

| Reason | Basis | Datasets |
| --- | --- | ---: |
| 1. back on the portal | evidence | 0 |
| 2. published again under a new identifier | evidence | 3 |
| 3. duplicate removed | evidence | 9 |
| 4. left the harvest source | conjecture | 2 |
| 5. cleared by the organisation | conjecture | 34 |
| 6. withdrawn alone, without evidence | conjecture | 6 |
| all | | 54 |

## Traces on the second snapshot

| Trace | Datasets |
| --- | ---: |
| a. a new record with the same title and organisation | 2 |
| b. another record with the same page name | 2 |
| c. a new record of the same organisation with the address of a resource | 3 |
| c. a record of the same organisation, already on the first snapshot, with the address of a resource | 5 |
| d. a dataset with the same title and organisation on the first snapshot, still on the portal | 5 |
| at least one of a to d | 12 |
| none of a to d | 42 |
| address of a resource held only by records of other organisations (listed, not a trace) | 0 |

## The portal today

Answers of `package_show` stored in `data/raw/removed_status_2026-12-04.json` (asked on 2026-12-04, without a login). CKAN 2.11.3 answers 403 when the dataset is still in the database but is not public (deleted or private) and 404 when no dataset has the identifier (purged, or never created).

| Answer of package_show | Reading (CKAN 2.11.3) | Datasets |
| --- | --- | ---: |
| 200 | active and public | 0 |
| 403 | not public (deleted or private) | 54 |
| 404 | not found (purged, or never created) | 0 |
| other or none | no usable answer | 0 |
| - | not checked | 0 |

## By organisation

| Organisation | Removed | Datasets on the first snapshot | Datasets on the second | New records between the snapshots |
| --- | ---: | ---: | ---: | --- |
| Αποκεντρωμένη Διοίκηση Αττικής | 15 | 77 | 63 | 2 (dataset: 1; decision: 1) |
| Περιφέρεια Αττικής | 14 | 478 | 465 | 2 (dataset: 1; decision: 1) |
| Δήμος Λαρισαίων | 6 | 31 | 29 | 4 (dataset: 4) |
| Περιφέρεια Κεντρικής Μακεδονίας | 5 | 20 | 18 | 3 (dataset: 3) |
| Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | 4 | 19 | 16 | 2 (dataset: 1; decision: 1) |
| ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | 4 | 11 | 7 | 0 |
| Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) | 2 | 2 | 0 | 1 (decision: 1) |
| Δήμος Αγίου Βασιλείου | 1 | 2 | 3 | 3 (dataset: 2; decision: 1) |
| Δήμος Φαρσάλων | 1 | 3 | 10 | 8 (dataset: 8) |
| Εθνικός Οργανισμός Εξετάσεων (ΕΟΕ) | 1 | 5 | 4 | 1 (decision: 1) |
| Μετοχικό Ταμείο Στρατού (ΜΤΣ) | 1 | 8 | 7 | 0 |

| Harvest source | Removed |
| --- | ---: |
| DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 5 |

## What kind of datasets

| Datasets | Removed (54) | All of the first snapshot (22,805) |
| --- | ---: | ---: |
| migrated from the previous portal | 31 (57.4%) | 7,392 (32.4%) |
| harvested from a source | 5 (9.3%) | 13,524 (59.3%) |
| published on the portal | 18 (33.3%) | 1,889 (8.3%) |
| without any resource | 0 (0.0%) | 73 (0.3%) |
| with at least one resource uploaded on the portal (a file or a DataStore table) | 23 (42.6%) | 7,156 (31.4%) |
| with at least one resource that the link checker of the portal found broken | 15 (27.8%) | 12,685 (55.6%) |
| mean final MQA score of the study (0 to 7.5) | 5.46 | 6.08 |
| median views | 14.5 | 4.0 |

Formats of the resources of the removed datasets (a dataset counts once for every format it has):

| Format | Datasets |
| --- | ---: |
| PHP | 17 |
| CSV | 15 |
| XLS | 7 |
| PDF | 6 |
| JSPX | 2 |
| .PDF | 1 |
| APPLICATION/XHTML+XML | 1 |
| DOC | 1 |
| HTML | 1 |
| TASK-FLOW | 1 |
| XLSX | 1 |
| no format | 5 |

Resources: 88; uploaded on the portal or in its DataStore 52; linked from elsewhere 36; checked by the link checker of the portal 83, of which broken 15.

## The removed datasets

Addresses as on the first snapshot; the pages are gone from the portal.

| Dataset | Organisation | Origin | Created | Portal today | Reason | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| [Αιτήματα αμοιβής κηδεμόνων σχολαζουσών κληρονομιών για το έτος 2025](https://data.gov.gr/dataset/aitimata-amoivis-kidemonon-scholazoyson-klironomion-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αιτήματα αποζημίωσης ιδιωτών λόγω τροχαίων με οχήματα του Ελληνικού Δημοσίου για το έτος 2025](https://data.gov.gr/dataset/aitimata-apozimiosis-idioton-logo-trochaion-me-ochimata-toy-ellinikoy-dimosioy-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αιτήματα ενίσχυσης - ανακατανομής πιστώσεων προς το Γενικό Λογιστήριο του Κράτους για το έτος 2025](https://data.gov.gr/dataset/aitimata-enischysis-anakatanomis-pistoseon-pros-to-geniko-logistirio-toy-kratoys-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αναμορφώσεις προϋπολογισμού](https://data.gov.gr/dataset/anamorfoseis-proypologismoy) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αποφάσεις διάθεσης κρατικών οχημάτων](https://data.gov.gr/dataset/apofaseis-diathesis-kratikon-ochimaton) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-07-06 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Διακηρύξεις](https://data.gov.gr/dataset/diakiryxeis) | Αποκεντρωμένη Διοίκηση Αττικής | migrated | 2025-11-18 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Εγκρίσεις υπερκατανάλωσης καυσίμων οχημάτων Α.Δ.Α.](https://data.gov.gr/dataset/egkriseis-yperkatanalosis-kaysimon-ochimaton-a-d-a) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-07-26 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Μηνιαία στοιχεία εκτέλεσης προϋπολογισμού έτους 2025](https://data.gov.gr/dataset/miniaia-stoicheia-ektelesis-proypologismoy-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Προκηρύξεις για διαγωνισμούς άνω των ορίων της Αποκεντρωμένης Διοίκησης Αττικής από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/prokiryxeis-gia-diagonismoys-ano-ton-orion-tis-apokentromenis-dioikisis-attikis-apo-to-etos-2017-kai) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-21 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Πρωτογενή αιτήματα γενικών προμηθειών και υπηρεσιών οργανικών μονάδων της Απoκεντρωμένης Διοίκησης Αττικής από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/protogeni-aitimata-genikon-promitheion-kai-ypiresion-organikon-monadon-tis-apokentromenis-dioikisis-) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-21 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Πρωτογενή αιτήματα οργανικών μονάδων της Αποκεντρωμένης Διοίκησης Αττικής για συντήρηση οχημάτων από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/protogeni-aitimata-organikon-monadon-tis-apokentromenis-dioikisis-attikis-gia-syntirisi-ochimaton-ap) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-21 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Στοιχεία διορισμών/ προσλήψεων για τα έτη 2021-2025](https://data.gov.gr/dataset/stoicheia-diorismon-proslipseon-gia-ta-eti-2021-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-16 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Στοιχεία κινητικότητας προσωπικού ( Μετατάξεων / Μεταφορών & Αποσπάσεων) για τα έτη 2021-2025](https://data.gov.gr/dataset/stoicheia-kinitikotitas-prosopikoy-metataxeon-metaforon-apospaseon-gia-ta-eti-2021-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-23 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Τριμηνιαία στοιχεία αποκλίσεων δημοσιονομικών στόχων έτους 2025](https://data.gov.gr/dataset/triminiaia-stoicheia-apokliseon-dimosionomikon-stochon-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Τριμηνιαία στοιχεία υλοποίησης δημοσιονομικών στόχων έτους 2025](https://data.gov.gr/dataset/triminiaia-stoicheia-ylopoiisis-dimosionomikon-stochon-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | published | 2026-06-30 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 15 datasets of Αποκεντρωμένη Διοίκηση Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Νέοι Γεωργοί Περιφ.Θεσσαλίας-2009 (Δ/νση Αγροτ.Υποθ.Θεσσαλίας)](https://data.gov.gr/dataset/neoi-gewrgoi-perif-8essalias-2009-d-nsh-agrot-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Νέοι Γεωργοί Περιφ.Θεσσαλίας-2014 (Δ/νση Αγροτ.Υποθ.Θεσσαλίας)](https://data.gov.gr/dataset/neoi-gewrgoi-perif-8essalias-2014-d-nsh-agrot-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΠΑΡΑΒΟΛΑ - ΠΡΟΣΤΙΜΑ (Δ/νση Αλλοδαπών και Μετανάστευσης)](https://data.gov.gr/dataset/parabola-prostima-d-nsh-allodapwn-kai-metanasteyshs) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Πρόωρη Συνταξιοδότηση Αγροτών (Δ/νση Αγρ.Υποθ. Θεσσαλίας)](https://data.gov.gr/dataset/prowrh-synta3iodothsh-agrotwn-d-nsh-agr-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | migrated | 2025-11-18 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αποφάσεις Διακυβέρνησης Δεδομένων Δήμου Αγίου Βασιλείου](https://data.gov.gr/dataset/apofaseis-diakyvernisis-dedomenon-dimoy-agioy-vasileioy) | Δήμος Αγίου Βασιλείου | published | 2026-10-07 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 1 dataset of Δήμος Αγίου Βασιλείου removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αποφάσεις Συνεδριάσεων Επιτροπής Ποιότητας Ζωής από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-epitrophs-poiothtas-zwhs-apo-to-2011) | Δήμος Λαρισαίων | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αποφάσεις Συνεδριάσεων Οικονομικής Επιτροπής από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-oikonomikhs-epitrophs-apo-to-2011) | Δήμος Λαρισαίων | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Αποφάσεις Συνεδριάσεων του Δημοτικού Συμβουλίου από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-toy-dhmotikoy-symboylioy-apo-to-2011) | Δήμος Λαρισαίων | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΔΙΕΥΘΥΝΣΕΙΣ-ΤΗΛΕΦΩΝΑ ΤΜΗΜΑΤΩΝ Δ/ΝΣΗΣ ΑΠΚΠ](https://data.gov.gr/dataset/diey8ynseis-thlefwna-tmhmatwn-d-nshs-apkp) | Δήμος Λαρισαίων | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΚΑΝΟΝΙΣΜΟΣ ΚΑΘΑΡΙΟΤΗΤΑΣ - ΔΗΜΟΣ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/kanonismos-ka8ariothtas-dhmos-larisaiwn) | Δήμος Λαρισαίων | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΠΛΗΡΟΦΟΡΙΑΚΟ ΔΕΛΤΙΟ - ΔΗΜΟΣ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/plhroforiako-deltio-dhmos-larisaiwn) | Δήμος Λαρισαίων | migrated | 2025-11-18 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 6 datasets of Δήμος Λαρισαίων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Ισολογισμός 2015 Δήμου Φαρσάλων](https://data.gov.gr/dataset/isologismos-2015-dhmoy-farsalwn) | Δήμος Φαρσάλων | migrated | 2025-11-17 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 1 dataset of Δήμος Φαρσάλων removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΑΠΟΦΑΣΕΙΣ](https://data.gov.gr/dataset/apofaseis) | Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) | published | 2026-10-21 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 2 datasets of Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΠΙΝΑΚΑΣ ΣΥΝΟΛΟΥ ΔΕΔΟΜΕΝΩΝ ΠΡΟΣ ΔΙΑΘΕΣΗ](https://data.gov.gr/dataset/pinakas-synoloy-dedomenon-pros-diathesi) | Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) | published | 2026-10-21 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 2 datasets of Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Απόφαση για διάθεση ανοικτών δεδομένων του Εθνικού Οργανισμού Εξετάσεων (Ε.Ο.Ε.)](https://data.gov.gr/dataset/apofasi-gia-diathesi-anoikton-dedomenon-toy-ethnikoy-organismoy-exetaseon-e-o-e) | Εθνικός Οργανισμός Εξετάσεων (ΕΟΕ) | published | 2026-09-08 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 1 dataset of Εθνικός Οργανισμός Εξετάσεων (ΕΟΕ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Απογραφή Μετόχων - Μερισματούχων Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/apografh-metoxwn-merismatoyxwn-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | migrated | 2025-11-17 | not public (deleted or private) | 6. withdrawn alone, without evidence (conjecture) | 1 dataset of Μετοχικό Ταμείο Στρατού (ΜΤΣ) removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΕΕ ΟΔΙΚΩΝ ΜΕΤΑΦΟΡΕΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-pee-odikwn-metaforewn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | d: dataset/attica-198-apofaseis-gia-eksetaseis-apokthshs-pee-odikwn-metaforewn has the same title and organisation and is still on the portal; portal on 2026-12-04: not public (403) |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΙΣΤΟΠΟΙΗΤΙΚΩΝ ADR ΟΔΗΓΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-pistopoihtikwn-adr-odhgwn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | d: dataset/attica-197-apofaseis-gia-eksetaseis-apokthshs-pistopoihtikwn-adr-odhgwn has the same title and organisation and is still on the portal; portal on 2026-12-04: not public (403) |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΤΥΧΙΟΥ ΡΑΔΙΟΕΡΑΣΙΤΕΧΝΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-ptyxioy-radioerasitexnwn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | d: dataset/attica-190-apofaseis-gia-eksetaseis-apokthshs-ptyxioy-radioerasitexnwn has the same title and organisation and is still on the portal; d: dataset/attica-285-radioerasitexnes has the same title and organisation and is still on the portal; d: dataset/attica-61-apofaseis-gia-eksetaseis-apokthshs-ptyxioy-radioerasitexnwn has the same title and organisation and is still on the portal; portal on 2026-12-04: not public (403) |
| [ΑΡΧΕΙΟ ΛΑΪΚΩΝ ΑΓΟΡΩΝ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/arxeio-laikwn-agorwn-attikhs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΔΕΛΤΙΑ ΤΥΠΟΥ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/deltia-typoy-perifereias-attikhs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | d: dataset/attica-63-deltia-typoy-perifereias-attikhs has the same title and organisation and is still on the portal; portal on 2026-12-04: not public (403) |
| [ΔΗΜΟΣΙΕΥΣΕΙΣ ΦΑΚΕΛΩΝ ΜΕΛΕΤΩΝ ΠΕΡΙΒΑΛΛΟΝΤΙΚΩΝ ΕΠΙΠΤΩΣΕΩΝ](https://data.gov.gr/dataset/dhmosieyseis-fakelwn-meletwn-periballontikwn-epiptwsewn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | d: dataset/attica-137-dhmosieyseis-fakelwn-meletwn-periballontikwn-epiptwsewn has the same title and organisation and is still on the portal; d: dataset/attica-444-dhmosieyseis-fakelwn-meletwn-periballontikwn-epiptwsewn has the same title and organisation and is still on the portal; c: dataset/prosklhseis-pinakes-8ematwn-apofaseis-perifereiakoy-symboylioy holds the address of 1 resource and was already on the first snapshot; portal on 2026-12-04: not public (403) |
| [ΔΙΑΓΩΝΙΣΜΟΙ-ΠΡΟΣΚΛΗΣΕΙΣ ΕΚΔΗΛΩΣΗΣ ΕΝΔΙΑΦΕΡΟΝΤΟΣ Ή ΜΕ ΔΙΑΠΡΑΓΜΑΤΕΥΣΗ ΤΙΜΗΣ](https://data.gov.gr/dataset/diagwnismoi-prosklhseis-ekdhlwshs-endiaferontos-h-me-diapragmateysh-timhs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | c: dataset/aiakhpyeeie holds the address of 1 resource and was already on the first snapshot; portal on 2026-12-04: not public (403) |
| [ΕΙΔΙΚΕΣ ΕΚΘΕΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΠΑΡΑΣΤΑΤΗ ΤΟΥ ΠΟΛΙΤΗ & ΤΗΣ ΕΠΙΧΕΙΡΗΣΗΣ](https://data.gov.gr/dataset/eidikes-ek8eseis-perifereiakoy-symparastath-toy-polith-and-ths-epixeirhshs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΕΤΗΣΙΕΣ ΕΚΘΕΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΠΑΡΑΣΤΑΤΗ ΤΟΥ ΠΟΛΙΤΗ & ΤΗΣ ΕΠΙΧΕΙΡΗΣΗΣ](https://data.gov.gr/dataset/ethsies-ek8eseis-perifereiakoy-symparastath-toy-polith-and-ths-epixeirhshs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΛΙΣΤΕΣ ΑΝΑΜΟΝΗΣ ΕΙΔΙΚΕΥΣΗΣ ΙΑΤΡΩΝ](https://data.gov.gr/dataset/listes-anamonhs-eidikeyshs-iatrwn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΜΕΤΑΦΟΡΑ ΜΑΘΗΤΩΝ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/metafora-ma8htwn-perifereias-attikhs) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΜΕΤΑΦΡΑΣΜΕΝΑ ΔΕΛΤΙΑ ΤΥΠΟΥ](https://data.gov.gr/dataset/metafrasmena-deltia-typoy) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΜΗΤΡΩΟ ΘΕΡΜΑΙΝΟΜΕΝΩΝ ΧΩΡΩΝ](https://data.gov.gr/dataset/mhtrwo-8ermainomenwn-xwrwn) | Περιφέρεια Αττικής | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 14 datasets of Περιφέρεια Αττικής removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΣΥΝΕΔΡΙΑΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΒΟΥΛΙΟΥ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/synedriaseis-perifereiakoy-symboylioy-perifereias-attikhs) | Περιφέρεια Αττικής | migrated | 2025-11-18 | not public (deleted or private) | 3. duplicate removed (evidence) | c: dataset/prosklhseis-pinakes-8ematwn-apofaseis-perifereiakoy-symboylioy holds the address of 1 resource and was already on the first snapshot; portal on 2026-12-04: not public (403) |
| [ΗΜΕΡΟΛΟΓΙΟ-ΛΙΑΝΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-__) | Περιφέρεια Κεντρικής Μακεδονίας | harvested: DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 2026-05-29 | not public (deleted or private) | 4. left the harvest source (conjecture) | harvested from DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΗΜΕΡΟΛΟΓΙΟ-ΛΙΑΝΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2026) | Περιφέρεια Κεντρικής Μακεδονίας | harvested: DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 2026-09-08 | not public (deleted or private) | 2. published again under a new identifier (evidence) | a: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2026, created 2026-11-14; b: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2026, created 2026-11-14; c: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2026, created 2026-11-14, holds the address of 1 resource; portal on 2026-12-04: not public (403) |
| [ΗΜΕΡΟΛΟΓΙΟ-ΧΟΝΔΡΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-__-1) | Περιφέρεια Κεντρικής Μακεδονίας | harvested: DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 2026-05-29 | not public (deleted or private) | 4. left the harvest source (conjecture) | harvested from DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας; no trace a to d; portal on 2026-12-04: not public (403) |
| [ΤΙΜΕΣ ΧΟΝΔΡΙΚΗΣ ΚΑΥΣΙΜΩΝ ΘΕΣΣΑΛΟΝΙΚΗΣ ΑΠΟ 2007 ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2007-2026) | Περιφέρεια Κεντρικής Μακεδονίας | harvested: DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 2026-09-08 | not public (deleted or private) | 2. published again under a new identifier (evidence) | a: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2007-2026, created 2026-11-14; b: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2007-2026, created 2026-11-14; c: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2007-2026, created 2026-11-14, holds the address of 1 resource; portal on 2026-12-04: not public (403) |
| [ΤΙΜΟΛΗΨΙΑ ΕΙΔΩΝ SUPER MARKET ΑΠΟ ΙΑΝΟΥΑΡΙΟ 2025 ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-super-market-2025-2026) | Περιφέρεια Κεντρικής Μακεδονίας | harvested: DCAT-AP RAISE Harvester Περιφέρειας Κεντρικής Μακεδονίας | 2026-09-10 | not public (deleted or private) | 2. published again under a new identifier (evidence) | c: dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2025-2026, created 2026-11-14, holds the address of 1 resource; portal on 2026-12-04: not public (403) |
| [Αντικειμενικός Προσδιορισμός Φορολογητέας Αξίας Ακινήτων - Διαγράμματα](https://data.gov.gr/dataset/antikeimenikos-prosdiorismos-forologhteas-a3ias-akinhtwn-diagrammata) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | migrated | 2025-11-18 | not public (deleted or private) | 3. duplicate removed (evidence) | c: dataset/diagrammata-zonon-timon-ekkinisis-toy-systimatos-antikeimenikoy-prosdiorismoy-forologiteas-axias-aki holds the address of 1 resource and was already on the first snapshot; portal on 2026-12-04: not public (403) |
| [Αντικειμενικός Προσδιορισμός Φορολογητέας Αξίας Ακινήτων - Εγγραφα](https://data.gov.gr/dataset/antikeimenikos-prosdiorismos-forologhteas-a3ias-akinhtwn-eggrafa) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | migrated | 2025-11-18 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
| [Απαλλοτριώσεις](https://data.gov.gr/dataset/attajjotp1woe1s) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | migrated | 2025-11-17 | not public (deleted or private) | 3. duplicate removed (evidence) | c: dataset/psifiako-archeio-apofaseon-kiryxis-anaklisis-kai-arsis-apallotriosis-kai-ktimatologikon-pinakon holds the address of 1 resource and was already on the first snapshot; portal on 2026-12-04: not public (403) |
| [Οδηγός Υποτροφιών / Βοηθημάτων / Βραβείων](https://data.gov.gr/dataset/https-www1-gsis-gr-gspp-dhpe-faces-adf-task-flow) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | migrated | 2025-11-17 | not public (deleted or private) | 5. cleared by the organisation (conjecture) | 4 datasets of ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ removed between the snapshots; no trace a to d; portal on 2026-12-04: not public (403) |
