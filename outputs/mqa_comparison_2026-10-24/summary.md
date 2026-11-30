# MQA: this project and data.europa.eu, snapshot of 2026-10-24

The scores of this project (`21_mqa.py`) were frozen with SHA-256 on 2026-11-29 before any value of data.europa.eu was read (project log); the three corrections of 2026-11-30, found by this comparison, were proved on the export of the portal and approved by the reviewer (`criteria/mqa_mapping.md`). The values of data.europa.eu come from its public SPARQL endpoint (`22_mqa_official.py`, `data/raw/mqa_official_2026-11-29`); data.europa.eu holds for every dataset the 18 indicators of the dataset, its score and its final score, and no measurement of distributions.

## Matching

| Datasets of data.europa.eu matched by | Datasets |
| --- | --- |
| id | 9,935 |
| other key | 12,989 |
| landing page | 2 |
| landing page of several records | 29 |
| none | 579 |

| Records of the snapshot | Records |
| --- | --- |
| In the snapshot | 22,993 |
| Matched, with a measurement of the current methodology | 22,667 |
| Matched, with measurements of the previous methodology only | 254 |
| Matched, without a measurement | 4 |
| Not found at data.europa.eu | 68 |

| Month of the final score of data.europa.eu | Records |
| --- | --- |
| 2026-09 | 36 |
| 2026-10 | 1,502 |
| 2026-11 | 21,129 |

## Indicators of the dataset

| Indicator | Both met | Both not met | Met here only | Met at data.europa.eu only |
| --- | --- | --- | --- | --- |
| Title | 22,667 | 0 | 0 | 0 |
| Description | 22,662 | 5 | 0 | 0 |
| Keyword usage | 22,315 | 352 | 0 | 0 |
| Categories | 22,160 | 505 | 2 | 0 |
| Geo search | 21,836 | 828 | 0 | 3 |
| Temporal coverage | 21,434 | 1,229 | 0 | 4 |
| Modification date | 22,667 | 0 | 0 | 0 |
| Date of issue | 22,667 | 0 | 0 | 0 |
| Related resource | 0 | 22,667 | 0 | 0 |
| Applicable legislation | 15,301 | 7,358 | 8 | 0 |
| Identifier | 22,667 | 0 | 0 | 0 |
| Landing page | 22,667 | 0 | 0 | 0 |
| Identifier (ADMS) | 0 | 22,667 | 0 | 0 |
| Publisher | 22,073 | 594 | 0 | 0 |
| Contact point | 7,482 | 15,182 | 0 | 3 |
| Access rights vocabulary | 22,604 | 63 | 0 | 0 |
| Access rights | 22,604 | 63 | 0 | 0 |
| Provenance | 0 | 22,667 | 0 | 0 |

## Scores

| What | Value |
| --- | --- |
| Same score of the dataset (within 0.01) | 22,651 of 22,667 (99.9%) |
| Mean final score here / at data.europa.eu | 6.08 / 6.07 |
| Same final score (within 0.01) | 12,619 (55.7%) |
| Mean difference, data.europa.eu minus this project | -0.006 |

| Difference of the final score (rounded to 0.25) | Records |
| --- | --- |
| -1.25 | 5 |
| -0.75 | 3 |
| -0.50 | 1 |
| -0.25 | 5,018 |
| +0.00 | 15,687 |
| +0.25 | 1,604 |
| +0.50 | 268 |
| +0.75 | 3 |
| +1.00 | 25 |
| +1.25 | 10 |
| +2.00 | 5 |
| +2.25 | 17 |
| +2.50 | 19 |
| +2.75 | 2 |

## Causes of the differences of the final score

| Cause | Records | Mean difference |
| --- | --- | --- |
| same score | 12,619 | +0.000 |
| changed after 24/10 | 683 | -0.001 |
| access-service addresses written alone | 56 | +1.940 |
| indicators of the dataset | 11 | -0.293 |
| endpoint tests of the described data services: not checked here, passed at data.europa.eu | 1,020 | +0.083 |
| endpoint tests of the described data services and accessibility tests | 95 | +0.145 |
| accessibility tests: passed at data.europa.eu, failed or not checked here | 1,936 | +0.175 |
| accessibility tests: passed here, failed at data.europa.eu | 5,877 | -0.142 |
| invalid addresses: scored 0 here, counted at data.europa.eu | 263 | +0.524 |
| other | 107 | +0.067 |

## Coverage of the indicators: MQA report of data.europa.eu and this project

The report of 2026-11-29 rates the catalogue 5.86 over 15,467 datasets, 36,661 distributions and 1,974 data services; this project rates the 22,993 records of the snapshot 6.06. The two sets of datasets differ, so the coverages are shown side by side, not as a test.

### Dataset

| Indicator | Report | This project |
| --- | --- | --- |
| Title | 100.0% | 100.0% |
| Description | 99.9% | 100.0% |
| Keyword usage | 98.1% | 98.4% |
| Categories | 97.8% | 97.3% |
| Geo search | 96.5% | 95.8% |
| Temporal coverage | 94.2% | 94.0% |
| Modification date | 100.0% | 100.0% |
| Date of issue | 100.0% | 100.0% |
| Related resource | 0.0% | 0.0% |
| Applicable legislation | 55.3% | 67.4% |
| Identifier | 100.0% | 100.0% |
| Landing page | 100.0% | 100.0% |
| Identifier (ADMS) | 0.0% | 0.0% |
| Publisher | 96.8% | 97.3% |
| Contact point | 44.4% | 33.5% |
| Access rights vocabulary | 99.3% | 99.7% |
| Access rights | 99.3% | 99.7% |
| Provenance | 0.0% | 0.0% |

### Distribution

| Indicator | Report | This project |
| --- | --- | --- |
| Description | 99.3% | 98.2% |
| Title | 100.0% | 100.0% |
| Date of issue | 100.0% | 100.0% |
| Modification date | 100.0% | 100.0% |
| Access URL | 99.9% | 97.1% |
| Format | 93.0% | 96.7% |
| Access URL accessibility test | 65.1% | 82.4% |
| Download URL | 98.1% | 95.8% |
| Download URL accessibility test | 61.4% | 83.3% |
| Media type | 37.3% | 54.0% |
| File size | 89.4% | 85.9% |
| Format from vocabulary | 90.1% | 95.6% |
| Non-proprietary | 51.2% | 62.9% |
| Machine readable | 48.3% | 62.1% |
| Media type from vocabulary | 37.3% | 53.9% |
| License information | 97.7% | 95.8% |
| License vocabulary | 97.7% | 95.8% |
| Rights | 95.3% | 87.6% |
| Documentation | 0.0% | 0.0% |
| Status | 0.0% | 0.0% |

### Data service

| Indicator | Report | This project |
| --- | --- | --- |
| Title | 100.0% | 93.6% |
| Keyword usage | 0.0% | 0.0% |
| Categories | 0.0% | 0.0% |
| Endpoint URL | 100.0% | 93.6% |
| Endpoint URL accessibility test | 57.6% | 0.0% |
| Landing page accessibility test | - | 0.0% |
| Format | 0.0% | 0.0% |
| Landing page | 0.0% | 0.0% |
| Format from vocabulary | 0.0% | 0.0% |
| Conforms To | 0.0% | 0.0% |
| Endpoint description | 0.0% | 0.0% |
| Serves dataset | 0.0% | 0.0% |
| Publisher | 0.0% | 0.0% |
| License information | 35.9% | 39.8% |
| License vocabulary | 35.9% | 39.8% |
| Description | 100.0% | 93.6% |
| Access rights | 0.0% | 0.0% |
| Documentation | 36.0% | 39.8% |

## The 36 datasets of the sample

| Sample | Dataset | Here | data.europa.eu | Difference | Cause | Indicators that differ |
| --- | --- | --- | --- | --- | --- | --- |
| S01 | [Γεωτεμάχια (όρια και ΚΑΕΚ) των περιοχών του "Λειτουργούντος Κτηματολογίου"](https://data.gov.gr/dataset/geotemachia-oria-kai-kaek-ton-periochon-toy-leitoyrgoyntos-ktimatologioy) | 5.2500 | [5.0000](https://data.europa.eu/data/datasets/17226281-9e0f-431f-b1a3-c9e807cdd3cd?locale=el) | -0.2500 | accessibility tests: passed here, failed at data.europa.eu | - |
| S02 | [Καλλικρατικοί Δήμοι](https://data.gov.gr/dataset/gis-ypen-wfd-wms-kallikratikoi_dimoi) | 6.5179 | [6.3750](https://data.europa.eu/data/datasets/gis-ypen-wfd-wms-kallikratikoi_dimoi?locale=el) | -0.1429 | accessibility tests: passed here, failed at data.europa.eu | - |
| S03 | [Δρομολόγια Σταθερών Συγκοινωνιών (ΜΕΤΡΟ, ΗΣΑΠ, ΤΡΑΜ)](https://data.gov.gr/dataset/dromologia-statheron-sygkoinonion-metro-isap-tram) | 5.2500 | [5.2500](https://data.europa.eu/data/datasets/4e897a75-975a-4ce7-af65-f32ea01f93b9?locale=el) | 0.0000 | same score | - |
| S04 | [Σημεία Υδροληψίας της Γεωβάσης ΕΜΣΥ (Εθνικό Μητρώο Σημείων Υδροληψίας) - περιοχή Ανατολικής Μακεδονίας & Θράκης](https://data.gov.gr/dataset/simeia-ydrolipsias-tis-geovasis-emsy-ethniko-mitroo-simeion-ydrolipsias-periochi-anatolikis-makedoni) | 5.0000 | [5.0833](https://data.europa.eu/data/datasets/050c321c-446a-4877-9775-181841496cd3?locale=el) | 0.0833 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S05 | [Λίστα με Μονάδες Φροντίδας Ηλικιωμένων](https://data.gov.gr/dataset/attica-43-lista-me-monades-frontidas-hlikiwmenwn) | 4.7500 | [4.8750](https://data.europa.eu/data/datasets/5998565f63f74ffd3df7685d3cf2ddbe?locale=el) | 0.1250 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
| S06 | [Τροχαία ατυχήματα](https://data.gov.gr/dataset/troxaia-atyxhmata) | 6.0417 | [5.9792](https://data.europa.eu/data/datasets/2778acd9-7e84-4712-a7a1-42419359a2ab?locale=el) | -0.0625 | accessibility tests: passed here, failed at data.europa.eu | - |
| S07 | [Διαχείριση Στοιχείων Παραγωγής Νωπού Γάλακτος](https://data.gov.gr/dataset/diacheirisi-stoicheion-paragogis-nopoy-galaktos) | 5.5833 | [5.6667](https://data.europa.eu/data/datasets/2d798cbc-ad9e-44b0-8ba0-b69e9a907f77?locale=el) | 0.0834 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S08 | ["ΑΡΙΘΜΟΣ ΕΚΠΑΙΔΕΥΤΙΚΩΝ ΔΗΜΟΣΙΑΣ ΔΕΥΤΕΡΟΒΑΘΜΙΑΣ ΕΚΠΑΙΔΕΥΣΗΣ, ΑΝΑ ΕΙΔΙΚΟΤΗΤΑ ΚΑΙ ΣΧΕΣΗ ΕΡΓΑΣΙΑΣ, ΑΝΑ ΠΕΡΙΦΕΡΕΙΑΚΗ ΔΙΕΥΘΥΝΣΗ ΕΚΠΑΙΔΕΥΣΗΣ ΓΙΑ ΤΟ ΣΧΟΛΙΚΟ ΕΤΟΣ 2024-2025 "](https://data.gov.gr/dataset/arithmos-ekpaideytikon-deyterovathmia-eidikotita-schesi-ergasias-2025) | 4.6667 | [4.7500](https://data.europa.eu/data/datasets/a8c1bddf-6ae2-4b51-a079-4ac22fa84327?locale=el) | 0.0833 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S09 | [Λίστα αναμονής ιατρών για ειδίκευση στα νοσοκομεία Αττικής](https://data.gov.gr/dataset/attica-92-lista-anamonhs-iatrwn-gia-eidikeysh-sta-nosokomeia-attikhs-2020) | 5.8750 | [6.0000](https://data.europa.eu/data/datasets/c0427e01947a1deec44569dd2a99ff93?locale=el) | 0.1250 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
| S10 | [ΕΝΑΡΜΟΝΙΣΜΕΝΟΣ ΔΕΙΚΤΗΣ ΤΙΜΩΝ ΚΑΤΑΝΑΛΩΤΗ (ΕνΔΤΚ)](https://data.gov.gr/dataset/enarmonismenos-deiktis-timon-katanaloti-endtk) | 5.4167 | [5.5000](https://data.europa.eu/data/datasets/18f134e5-9e77-4b1b-874b-386bfeac17f9?locale=el) | 0.0833 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S11 | [Δρομολόγια Οδικών Συγκοινωνιών (Λεωφορεία, Τρόλεϊ)](https://data.gov.gr/dataset/dromologia-odikon-sygkoinonion-leoforeia-trolei) | 4.7500 | [5.0000](https://data.europa.eu/data/datasets/fb049bb1-aea6-4443-95fa-8b941dd6a057?locale=el) | 0.2500 | other | - |
| S12 | [Δεδομένα αστικών συγκοινωνιών Π.Ε. Θεσσαλονίκης](https://data.gov.gr/dataset/dedomena-astikon-sygkoinonion-p-e-thessalonikis) | 6.5577 | [6.5625](https://data.europa.eu/data/datasets/42c9a7da-c86c-48b1-914c-f340e8bef00d?locale=el) | 0.0048 | same score | - |
| S13 | [Σύνολα Δεδομένων Οργανισμού Αστικών Συγκοινωνιών - GTFS](https://data.gov.gr/dataset/oasth-gtfs) | 5.0000 | [5.0833](https://data.europa.eu/data/datasets/87f127e9-9d06-42b8-8793-029761e28bce?locale=el) | 0.0833 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S14 | [Υπηρεσίες Δήμου Πατρέων ](https://data.gov.gr/dataset/ypiresies-dimoy-patreon) | 6.3665 | [6.3494](https://data.europa.eu/data/datasets/a8e8d502-6875-4d67-b51d-1632c9f082dd?locale=el) | -0.0171 | accessibility tests: passed here, failed at data.europa.eu | - |
| S15 | [ΧΩΡΟΙ - ΘΕΣΕΙΣ ΣΤΑΘΜΕΥΣΗΣ](https://data.gov.gr/dataset/https-www-nafpaktos-gr-el-prosvasi) | 5.3611 | [5.6111](https://data.europa.eu/data/datasets/96ec2d39-3a1b-4372-9614-d86dbd361415?locale=el) | 0.2500 | endpoint tests of the described data services and accessibility tests | - |
| S16 | [Θεσμοθετημένες περιοχές NATURA 2000](https://data.gov.gr/dataset/thesmothetimenes-perioches-natura-2000) | 5.7500 | [5.5000](https://data.europa.eu/data/datasets/ba30b9cd-e16b-4b6d-8f15-c558366864bf?locale=el) | -0.2500 | accessibility tests: passed here, failed at data.europa.eu | - |
| S17 | [Σταθμοί Παραγωγής Ηλεκτρικής Ενέργειας από ΑΠΕ](https://data.gov.gr/dataset/apd-kritis-harv2-__) | 5.2500 | [5.3750](https://data.europa.eu/data/datasets/bbc6c56a-a429-44ea-a651-54b535d586c5?locale=el) | 0.1250 | other | - |
| S18 | [Κάλυψη γης - Μεταβολές Corine Land Cover 2012 - 2018](https://data.gov.gr/dataset/gis-syros-ermoupolis-wms-syros-lcv_pol_corine_land_cover_2012_2018) | 6.5179 | [6.3750](https://data.europa.eu/data/datasets/gis-syros-ermoupolis-wms-syros-lcv_pol_corine_land_cover_2012_2018?locale=el) | -0.1429 | accessibility tests: passed here, failed at data.europa.eu | - |
| S19 | [Μετεωρολογικά Δεδομένα σταθμού ΠΑΡΝΗΘΑ](https://data.gov.gr/dataset/emy-station-189) | 5.4167 | [5.5000](https://data.europa.eu/data/datasets/ee8e1c94-6c77-4ff0-a331-0c22e97dc780?locale=el) | 0.0833 | endpoint tests of the described data services: not checked here, passed at data.europa.eu | - |
| S20 | [Ημερήσιες μετεωρολογικές παράμετροι για την περίοδο 2010-2023 από 54 μετεωρολογικούς σταθμούς](https://data.gov.gr/dataset/stations-data) | 5.5000 | [5.7500](https://data.europa.eu/data/datasets/cee4f7c1-68b3-4014-b7c7-926584b7bfe5?locale=el) | 0.2500 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
| S21 | [Βροχομετρικά στοιχεία 56 σταθμών της Νήσου Κρήτης](https://data.gov.gr/dataset/apd-kritis-harv2-56) | 5.3958 | [5.4375](https://data.europa.eu/data/datasets/b5cdcde6-74e8-48df-889c-edf664bf8543?locale=el) | 0.0417 | other | - |
| S22 | [Προσωρινοί πίνακες κατάταξης - Γ.Πρ. 21487- 13-03-2024 - Έκδοση προσωρινού πίνακα κατάταξης επενδυτικών σχεδίων που υποβλήθηκαν προς υπαγωγή στο καθεστώς ενίσχυσης "Ενίσχυση Τουριστικών Επενδύσεων" (β΄ κύκλος) στο Υπουργείο Ανάπτυξης](https://data.gov.gr/dataset/prosorinoi-pinakes-katataxis-g-pr-21487-13-03-2024-ekdosi-prosorinoy-pinaka-katataxis-ependytikon-sc) | 6.0000 | [6.0000](https://data.europa.eu/data/datasets/9e3d5d98-4c73-4762-b1c1-59f1fdcd965c?locale=el) | 0.0000 | same score | - |
| S23 | [Athens Business Open Data - STIRData model](https://data.gov.gr/dataset/athens-business-open-data-stirdata-model) | 5.1250 | [5.1250](https://data.europa.eu/data/datasets/dd44a581-f17e-49e8-a9d1-15220f4be16f?locale=el) | 0.0000 | same score | - |
| S24 | [ΑΠΟΦΑΣΕΙΣ ΕΓΚΡΙΣΗΣ ΠΕΡΙΒΑΛΛΟΝΤΙΚΩΝ ΟΡΩΝ (ΛΕΣΒΟΣ-ΛΗΜΝΟΣ)](https://data.gov.gr/dataset/apofaseis-egkrisis-perivallontikon-oron-lesvos-limnos) | 5.5833 | [5.3333](https://data.europa.eu/data/datasets/46fb11ea-e352-42fc-b5a8-90f058faed2a?locale=el) | -0.2500 | indicators of the dataset | legislation |
| S25 | [ΣΤΑΤΙΣΤΙΚΑ ΔΙΑΤΡΟΦΗΣ ΦΕΒΡΟΥΑΡΙΟΥ 2017](https://data.gov.gr/dataset/statistika-diatrofhs-febroyarioy-2017) | 6.2500 | [6.2500](https://data.europa.eu/data/datasets/a7a059c9-fe6a-4bac-8a7f-aeca6957a072?locale=el) | 0.0000 | same score | - |
| S26 | [ΣΤΑΤΙΣΤΙΚΑ ΙΧΘΥΟΣΚΑΛΑΣ ΘΕΣΣΑΛΟΝΙΚΗΣ ΜΑΡΤΙΟΣ 2020](https://data.gov.gr/dataset/statistika-ix8yoskalas-8essalonikhs-martios-2020) | 4.2500 | [4.7500](https://data.europa.eu/data/datasets/a56b8003-cf25-4d45-bfc2-91568f8ffe07?locale=el) | 0.5000 | invalid addresses: scored 0 here, counted at data.europa.eu | - |
| S27 | [ΤΡΟΠΟΠΟΙΗΣΗ ΡΥΜΟΤΟΜΙΚΟΥ (ΦΕΚ 463/Δ/1998-07-03)](https://data.gov.gr/dataset/gis-agrinio-wms-only-agriniotrm-trm_ras_123107fs000463_1998_geo) | 6.3750 | [6.3750](https://data.europa.eu/data/datasets/gis-agrinio-wms-only-agriniotrm-trm_ras_123107fs000463_1998_geo?locale=el) | 0.0000 | same score | - |
| S28 | [Σχέδιο ΠΕ περιοχής Ατσαλένιο \| Μωσαϊκό](https://data.gov.gr/dataset/gis-heraklion-wms-only-herakliopef-pef_ras_atsalenio_mosaic_geo) | 6.2083 | [6.3750](https://data.europa.eu/data/datasets/gis-heraklion-wms-only-herakliopef-pef_ras_atsalenio_mosaic_geo?locale=el) | 0.1667 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
| S29 | [ΠΙΝΑΚΕΣ ΤΙΜΟΛΗΨΙΩΝ ΣΥΡΟΥ](https://data.gov.gr/dataset/pinakes-timolhpsiwn-syroy) | 6.2500 | [6.2500](https://data.europa.eu/data/datasets/78b5e491-779e-47cf-b8af-5f08bfdb58ba?locale=el) | 0.0000 | same score | - |
| S30 | [Διάγραμμα Τροποποιήσεως του Ρυμοτομικού Σχεδίου της Πόλης Χανίων](https://data.gov.gr/dataset/gis-chania-wms-only-chaniatsp-tsp_ras_fek_2003_739_d_200_geo) | 6.3750 | [6.3333](https://data.europa.eu/data/datasets/gis-chania-wms-only-chaniatsp-tsp_ras_fek_2003_739_d_200_geo?locale=el) | -0.0417 | accessibility tests: passed here, failed at data.europa.eu | - |
| S31 | [ΠΡΟΓΡΑΜΜΑΤΙΚΕΣ ΣΥΜΒΑΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/programmatikes-symbaseis-perifereias-attikhs) | 6.2500 | [6.2500](https://data.europa.eu/data/datasets/35499271-3a01-45b4-9365-c7ce24735919?locale=el) | 0.0000 | same score | - |
| S32 | [Περιβαλλοντικοί έλεγχοι έτους 2014 από τη Δ/νση Περιβάλλοντος & Χωρικού Σχεδιασμού Π.Δ.Ε.](https://data.gov.gr/dataset/periballontikoi-elegxoi-etoys-2014-apo-th-d-nsh-periballontos-and-xwrikoy-sxediasmoy-p-d-e) | 6.2500 | [6.2500](https://data.europa.eu/data/datasets/27fc8b83-e95f-46a0-a24d-232a0c9d58a0?locale=el) | 0.0000 | same score | - |
| S33 | [Διάγραμμα - ΦΕΚ 130/Δ/2001-02-21](https://data.gov.gr/dataset/gis-maroussi-wms-only-maroussirym-rym_015784fs000130_2001e) | 6.3750 | [6.3750](https://data.europa.eu/data/datasets/gis-maroussi-wms-only-maroussirym-rym_015784fs000130_2001e?locale=el) | 0.0000 | same score | - |
| S34 | [Αποθετήριο ΤΕΧΝΗ](https://data.gov.gr/dataset/ekt-searchculture-dataset-__-15) | 6.5000 | [6.3750](https://data.europa.eu/data/datasets/tehni_thes?locale=el) | -0.1250 | changed after 24/10 | - |
| S35 | [Συνεδριάσεις Επιτροπής Αθλητισμού & Παιδείας Περιφέρειας Αττικής](https://data.gov.gr/dataset/attica-443-synedriaseis-epitrophs-athlhtismoy-paideias-perifereias-attikhs) | 4.5000 | [4.6250](https://data.europa.eu/data/datasets/3e083753a7bdb28dff53c148d51737b1?locale=el) | 0.1250 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
| S36 | [Διάγραμμα Τροποποίησης - T1936A404_69912_500_01](https://data.gov.gr/dataset/gis-heraklion-wms-only-herakliotsp-t1936a404_69912_500_01) | 6.2083 | [6.3750](https://data.europa.eu/data/datasets/gis-heraklion-wms-only-herakliotsp-t1936a404_69912_500_01?locale=el) | 0.1667 | accessibility tests: passed at data.europa.eu, failed or not checked here | - |
