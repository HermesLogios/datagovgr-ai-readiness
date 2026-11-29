# Persistent identifier (M7) with the second snapshot, 2026-10-24 and 2026-11-25

Comparison of the snapshots `catalog_2026-10-24.jsonl.gz` and `catalog_2026-11-25.jsonl.gz` by the identifier of every dataset and of every resource (`DECISIONS.md` #33, point e). The bundle that the portal generates is left out. Rule a: a resource at another host, at another address on the same host, or created again at a new address has an address that changes, so the dataset scores at most 1. Rules b to e: a record created again at the same address, a file of the portal with another file name, a withdrawn resource and a renamed dataset do not change the score. Rule f: datasets removed from the catalogue are not scored again. Rule g: the scores of M7 of the catalogue stay those of the first snapshot; the counts below are for the study. The scores of the sample are proposals until the review.

## The two snapshots

| Datasets | Count |
| --- | ---: |
| in the first snapshot (2026-10-24) | 22,805 |
| in the second snapshot (2026-11-25) | 23,157 |
| in both | 22,751 |
| renamed: same identifier, another name (rule e) | 4 |
| only in the first: removed from the catalogue (rule f) | 54 |
| of these, created again under the same name with a new identifier | 2 |
| only in the second: new | 406 |

## Resources of the datasets present in both snapshots

A dataset can show more than one kind of change.

| Change | Rule | Datasets | Resources |
| --- | --- | ---: | ---: |
| same resource, same address | - | 21,804 | 83,605 |
| same resource, file of the portal with another file name | c: no change of the score | 9 | 32 |
| same resource, another host | a: at most 1 | 6 | 6 |
| same resource, another address on the same host | a: at most 1 | 2 | 2 |
| record created again under the same name, at a new address | a: at most 1 | 237 | 878 |
| record created again under the same name, at the same address | b: no change of the score | 634 | 2,146 |
| resource removed, without a resource of the same name in its place | d: no change of the score | 15 | 25 |
| resource added | - | 41 | 165 |

Datasets with an address that changed (rule a): 245; of these, 9 scored 2 in M7 on the first snapshot. The scores of the catalogue stay those of the first snapshot (rule g): 400 of the 22,805 datasets of the first snapshot score below 2 (1.8%); rule a would add 9.

M7 of each snapshot alone (`04_metadata_checks.py`), datasets in both: the same score for 22,749, another score for 2 (1 to 2: 1, 2 to 1: 1).

## Records created again, by organisation

Datasets in both snapshots with at least one record created again under the same name.

| Organisation | At a new address (rule a) | At the same address (rule b) |
| --- | ---: | ---: |
| Περιφέρεια Αττικής | 236 | 79 |
| Αποκεντρωμένη Διοίκηση Κρήτης | 0 | 299 |
| Εθνικό Κέντρο Τεκμηρίωσης (ΕΚΤ) | 0 | 256 |
| Υπουργείο Τουρισμού | 1 | 0 |
| all | 237 | 634 |

## Same resource at another address

| Dataset | Organisation | Change | Rule |
| --- | --- | --- | --- |
| [Ετήσια στατιστικά στοιχεία μελών ΓΕΩΤ.Ε.Ε.](https://data.gov.gr/dataset/ethsia-statistika-stoixeia-melwn-gewt-e-e) | Γεωτεχνικό Επιμελητήριο Ελλάδας (ΓΕΩΤΕΕ) | same resource, file of the portal with another file name: 1 | c |
| [Πορεία εκτέλεσης ετήσιου προϋπολογισμού του ΓΕΩΤ.Ε.Ε.](https://data.gov.gr/dataset/poreia-ekteleshs-ethsioy-proypologismoy-toy-gewt-e-e) | Γεωτεχνικό Επιμελητήριο Ελλάδας (ΓΕΩΤΕΕ) | same resource, file of the portal with another file name: 1 | c |
| [Έκδοση προσωρινής άδειας λειτουργίας της Αθλητικής εγκατάστασης - ΚΛΕΙΣΤΟ ΓΥΜΝΑΣΤΗΡΙΟ ΚΑΤΩ ΝΕΥΡΟΚΟΠΙΟΥ](https://data.gov.gr/dataset/ekdosi-prosorinis-adeias-leitoyrgias-tis-athlitikis-egkatastasis-kleisto-gymnastirio-kato-neyrokopio) | Δήμος Κάτω Νευροκοπίου | same resource, file of the portal with another file name: 1 | c |
| [Τηλεφωνικός κατάλογος & e-mail υπηρεσιών Δήμου Καλαμαριάς](https://data.gov.gr/dataset/thlefwnikos-katalogos-and-e-mail-yphresiwn-dhmoy-kalamarias) | Δήμος Καλαμαριάς | same resource, another address on the same host: 1 | a |
| [ΧΩΡΙΚΟΣ ΕΝΤΟΠΙΣΜΟΣ ΘΕΣΕΩΝ ΧΩΡΩΝ ΠΟΛΙΤΙΣΜΟΥ ΔΗΜΟΥ ΚΑΡΔΙΤΣΑΣ](https://data.gov.gr/dataset/chorikos-entopismos-theseon-choron-politismoy-dimoy-karditsas) | Δήμος Καρδίτσας | same resource, another address on the same host: 1 | a |
| [Πολύγωνα (όρια και χαρακτηρισμοί) των Δασικών Χαρτών ανά Περιφέρεια](https://data.gov.gr/dataset/polygona-oria-kai-charaktirismoi-ton-dasikon-charton-ana-perifereia) | Ελληνικό Κτηματολόγιο | same resource, file of the portal with another file name: 13 | c |
| [Ανακοινώσεις Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/anakoinwseis-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Εντυπα αιτήσεων ΜΤΣ](https://data.gov.gr/dataset/entypa-aithsewn-mts) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, file of the portal with another file name: 10 | c |
| [Οικονομικές Καταστάσεις Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/oikonomikes-katastaseis-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Περίληψη Διακήρυξης Διαγωνισμών Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/perilhpsh-diakhry3hs-diagwnismwn-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Προσκλήσεις εκδήλωσης ενδιαφέροντος Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/prosklhseis-ekdhlwshs-endiaferontos-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Στοιχεία Επικοινωνίας Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/stoixeia-epikoinwnias-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Χρηματοοικονομικές Καταστάσεις Κληροδοτημάτων](https://data.gov.gr/dataset/xrhmatooikonomikes-katastaseis-klhrodothmatwn) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | same resource, another host: 1 | a |
| [Βασικό Δίκτυο Διαδρομών Λεωφορείων-Τρόλεϊ στην περιφέρεια Αττικής-ΟΑΣΑ](https://data.gov.gr/dataset/vasiko-diktyo-diadromon-leoforeion-trolei-stin-perifereia-attikis-oasa) | Οργανισμός Αστικών Συγκοινωνιών Αθηνών (ΟΑΣΑ) | same resource, file of the portal with another file name: 1 | c |
| [Δίκτυο πώλησης εισιτηρίων/καρτών-ΟΑΣΑ](https://data.gov.gr/dataset/diktyo-polisis-eisitirion-karton-oasa) | Οργανισμός Αστικών Συγκοινωνιών Αθηνών (ΟΑΣΑ) | same resource, file of the portal with another file name: 2 | c |
| [Πίνακας Γραμμών Λεωφορείων-Τρόλεϊ ανά Δήμο στην περιφέρεια Αττικής-ΟΑΣΑ](https://data.gov.gr/dataset/pinakas-grammon-leoforeion-trolei-ana-dimo-stin-perifereia-attikis-oasa) | Οργανισμός Αστικών Συγκοινωνιών Αθηνών (ΟΑΣΑ) | same resource, file of the portal with another file name: 1 | c |
| [Στάσεις Λεωφορείων-Τρόλεϊ, περιφέρεια Αττικής-ΟΑΣΑ](https://data.gov.gr/dataset/staseis-leoforeion-trolei-perifereia-attikis-oasa) | Οργανισμός Αστικών Συγκοινωνιών Αθηνών (ΟΑΣΑ) | same resource, file of the portal with another file name: 2 | c |

## Renamed datasets

| Dataset | Organisation | Name on the first snapshot | Name on the second snapshot |
| --- | --- | --- | --- |
| [ΙΣΟΛΟΓΙΣΜΟΣ - ΔΗΜΟΣ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/larissa-isologismos) | Δήμος Λαρισαίων | isologismos-dhmos-larisaiwn | larissa-isologismos |
| [ΠΡΟΥΠΟΛΟΓΙΣΜΟΣ ΔΗΜΟΥ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/larissa-proypologismos) | Δήμος Λαρισαίων | proypologismos-dhmoy-larisaiwn | larissa-proypologismos |
| [Δημοσίευση στοιχείων εκτέλεσης προϋπολογισμού ΕΠΜΑΣ κατά το χρονικό διάστημα 1.8.2026 έως 31.8.2026](https://data.gov.gr/dataset/dimosieysi-stoicheion-ektelesis-proypologismoy-epmas) | Εθνική Πινακοθήκη - Μουσείο Αλεξάνδρου Σούτσου | dimosieysi-stoicheion-ektelesis-proypologismoy-epmas-kata-to-chroniko-diastima-1-8-2026-eos-31-8-202 | dimosieysi-stoicheion-ektelesis-proypologismoy-epmas |
| [Στατιστικά Στοιχεία Θέσεων Πρακτικής Άσκησης](https://data.gov.gr/dataset/statistika-stoicheia-theseon-praktikis-askisis-ps-atlas) | Εθνικό Δίκτυο Υποδομών Τεχνολογίας και Έρευνας (ΕΔΥΤΕ) | grnet_atlas | statistika-stoicheia-theseon-praktikis-askisis-ps-atlas |

## Datasets removed from the catalogue

Addresses as on the first snapshot.

| Dataset | Organisation | Created again under the same name |
| --- | --- | --- |
| [Αιτήματα αμοιβής κηδεμόνων σχολαζουσών κληρονομιών για το έτος 2025](https://data.gov.gr/dataset/aitimata-amoivis-kidemonon-scholazoyson-klironomion-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Αιτήματα αποζημίωσης ιδιωτών λόγω τροχαίων με οχήματα του Ελληνικού Δημοσίου για το έτος 2025](https://data.gov.gr/dataset/aitimata-apozimiosis-idioton-logo-trochaion-me-ochimata-toy-ellinikoy-dimosioy-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Αιτήματα ενίσχυσης - ανακατανομής πιστώσεων προς το Γενικό Λογιστήριο του Κράτους για το έτος 2025](https://data.gov.gr/dataset/aitimata-enischysis-anakatanomis-pistoseon-pros-to-geniko-logistirio-toy-kratoys-gia-to-etos-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Αναμορφώσεις προϋπολογισμού](https://data.gov.gr/dataset/anamorfoseis-proypologismoy) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Αποφάσεις διάθεσης κρατικών οχημάτων](https://data.gov.gr/dataset/apofaseis-diathesis-kratikon-ochimaton) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Διακηρύξεις](https://data.gov.gr/dataset/diakiryxeis) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Εγκρίσεις υπερκατανάλωσης καυσίμων οχημάτων Α.Δ.Α.](https://data.gov.gr/dataset/egkriseis-yperkatanalosis-kaysimon-ochimaton-a-d-a) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Μηνιαία στοιχεία εκτέλεσης προϋπολογισμού έτους 2025](https://data.gov.gr/dataset/miniaia-stoicheia-ektelesis-proypologismoy-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Προκηρύξεις για διαγωνισμούς άνω των ορίων της Αποκεντρωμένης Διοίκησης Αττικής από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/prokiryxeis-gia-diagonismoys-ano-ton-orion-tis-apokentromenis-dioikisis-attikis-apo-to-etos-2017-kai) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Πρωτογενή αιτήματα γενικών προμηθειών και υπηρεσιών οργανικών μονάδων της Απoκεντρωμένης Διοίκησης Αττικής από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/protogeni-aitimata-genikon-promitheion-kai-ypiresion-organikon-monadon-tis-apokentromenis-dioikisis-) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Πρωτογενή αιτήματα οργανικών μονάδων της Αποκεντρωμένης Διοίκησης Αττικής για συντήρηση οχημάτων από το έτος 2017 και εφεξής](https://data.gov.gr/dataset/protogeni-aitimata-organikon-monadon-tis-apokentromenis-dioikisis-attikis-gia-syntirisi-ochimaton-ap) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Στοιχεία διορισμών/ προσλήψεων για τα έτη 2021-2025](https://data.gov.gr/dataset/stoicheia-diorismon-proslipseon-gia-ta-eti-2021-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Στοιχεία κινητικότητας προσωπικού ( Μετατάξεων / Μεταφορών & Αποσπάσεων) για τα έτη 2021-2025](https://data.gov.gr/dataset/stoicheia-kinitikotitas-prosopikoy-metataxeon-metaforon-apospaseon-gia-ta-eti-2021-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Τριμηνιαία στοιχεία αποκλίσεων δημοσιονομικών στόχων έτους 2025](https://data.gov.gr/dataset/triminiaia-stoicheia-apokliseon-dimosionomikon-stochon-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Τριμηνιαία στοιχεία υλοποίησης δημοσιονομικών στόχων έτους 2025](https://data.gov.gr/dataset/triminiaia-stoicheia-ylopoiisis-dimosionomikon-stochon-etoys-2025) | Αποκεντρωμένη Διοίκηση Αττικής | no |
| [Νέοι Γεωργοί Περιφ.Θεσσαλίας-2009 (Δ/νση Αγροτ.Υποθ.Θεσσαλίας)](https://data.gov.gr/dataset/neoi-gewrgoi-perif-8essalias-2009-d-nsh-agrot-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | no |
| [Νέοι Γεωργοί Περιφ.Θεσσαλίας-2014 (Δ/νση Αγροτ.Υποθ.Θεσσαλίας)](https://data.gov.gr/dataset/neoi-gewrgoi-perif-8essalias-2014-d-nsh-agrot-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | no |
| [ΠΑΡΑΒΟΛΑ - ΠΡΟΣΤΙΜΑ (Δ/νση Αλλοδαπών και Μετανάστευσης)](https://data.gov.gr/dataset/parabola-prostima-d-nsh-allodapwn-kai-metanasteyshs) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | no |
| [Πρόωρη Συνταξιοδότηση Αγροτών (Δ/νση Αγρ.Υποθ. Θεσσαλίας)](https://data.gov.gr/dataset/prowrh-synta3iodothsh-agrotwn-d-nsh-agr-ypo8-8essalias) | Αποκεντρωμένη Διοίκηση Θεσσαλίας - Στερεάς Ελλάδας (ΑΔΘΣΕ) | no |
| [Αποφάσεις Διακυβέρνησης Δεδομένων Δήμου Αγίου Βασιλείου](https://data.gov.gr/dataset/apofaseis-diakyvernisis-dedomenon-dimoy-agioy-vasileioy) | Δήμος Αγίου Βασιλείου | no |
| [Αποφάσεις Συνεδριάσεων Επιτροπής Ποιότητας Ζωής από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-epitrophs-poiothtas-zwhs-apo-to-2011) | Δήμος Λαρισαίων | no |
| [Αποφάσεις Συνεδριάσεων Οικονομικής Επιτροπής από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-oikonomikhs-epitrophs-apo-to-2011) | Δήμος Λαρισαίων | no |
| [Αποφάσεις Συνεδριάσεων του Δημοτικού Συμβουλίου από το 2011](https://data.gov.gr/dataset/apofaseis-synedriasewn-toy-dhmotikoy-symboylioy-apo-to-2011) | Δήμος Λαρισαίων | no |
| [ΔΙΕΥΘΥΝΣΕΙΣ-ΤΗΛΕΦΩΝΑ ΤΜΗΜΑΤΩΝ Δ/ΝΣΗΣ ΑΠΚΠ](https://data.gov.gr/dataset/diey8ynseis-thlefwna-tmhmatwn-d-nshs-apkp) | Δήμος Λαρισαίων | no |
| [ΚΑΝΟΝΙΣΜΟΣ ΚΑΘΑΡΙΟΤΗΤΑΣ - ΔΗΜΟΣ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/kanonismos-ka8ariothtas-dhmos-larisaiwn) | Δήμος Λαρισαίων | no |
| [ΠΛΗΡΟΦΟΡΙΑΚΟ ΔΕΛΤΙΟ - ΔΗΜΟΣ ΛΑΡΙΣΑΙΩΝ](https://data.gov.gr/dataset/plhroforiako-deltio-dhmos-larisaiwn) | Δήμος Λαρισαίων | no |
| [Ισολογισμός 2015 Δήμου Φαρσάλων](https://data.gov.gr/dataset/isologismos-2015-dhmoy-farsalwn) | Δήμος Φαρσάλων | no |
| [ΑΠΟΦΑΣΕΙΣ](https://data.gov.gr/dataset/apofaseis) | Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) | no |
| [ΠΙΝΑΚΑΣ ΣΥΝΟΛΟΥ ΔΕΔΟΜΕΝΩΝ ΠΡΟΣ ΔΙΑΘΕΣΗ](https://data.gov.gr/dataset/pinakas-synoloy-dedomenon-pros-diathesi) | Δημοτική Επιχείρηση Ύδρευσης Αποχέτευσης Λαμίας (ΔΕΥΑΛ) | no |
| [Απόφαση για διάθεση ανοικτών δεδομένων του Εθνικού Οργανισμού Εξετάσεων (Ε.Ο.Ε.)](https://data.gov.gr/dataset/apofasi-gia-diathesi-anoikton-dedomenon-toy-ethnikoy-organismoy-exetaseon-e-o-e) | Εθνικός Οργανισμός Εξετάσεων (ΕΟΕ) | no |
| [Απογραφή Μετόχων - Μερισματούχων Μετοχικό Ταμείο Στρατού](https://data.gov.gr/dataset/apografh-metoxwn-merismatoyxwn-metoxiko-tameio-stratoy) | Μετοχικό Ταμείο Στρατού (ΜΤΣ) | no |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΕΕ ΟΔΙΚΩΝ ΜΕΤΑΦΟΡΕΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-pee-odikwn-metaforewn) | Περιφέρεια Αττικής | no |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΙΣΤΟΠΟΙΗΤΙΚΩΝ ADR ΟΔΗΓΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-pistopoihtikwn-adr-odhgwn) | Περιφέρεια Αττικής | no |
| [ΑΠΟΦΑΣΕΙΣ ΓΙΑ ΕΞΕΤΑΣΕΙΣ ΑΠΟΚΤΗΣΗΣ ΠΤΥΧΙΟΥ ΡΑΔΙΟΕΡΑΣΙΤΕΧΝΩΝ](https://data.gov.gr/dataset/apofaseis-gia-e3etaseis-apokthshs-ptyxioy-radioerasitexnwn) | Περιφέρεια Αττικής | no |
| [ΑΡΧΕΙΟ ΛΑΪΚΩΝ ΑΓΟΡΩΝ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/arxeio-laikwn-agorwn-attikhs) | Περιφέρεια Αττικής | no |
| [ΔΕΛΤΙΑ ΤΥΠΟΥ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/deltia-typoy-perifereias-attikhs) | Περιφέρεια Αττικής | no |
| [ΔΗΜΟΣΙΕΥΣΕΙΣ ΦΑΚΕΛΩΝ ΜΕΛΕΤΩΝ ΠΕΡΙΒΑΛΛΟΝΤΙΚΩΝ ΕΠΙΠΤΩΣΕΩΝ](https://data.gov.gr/dataset/dhmosieyseis-fakelwn-meletwn-periballontikwn-epiptwsewn) | Περιφέρεια Αττικής | no |
| [ΔΙΑΓΩΝΙΣΜΟΙ-ΠΡΟΣΚΛΗΣΕΙΣ ΕΚΔΗΛΩΣΗΣ ΕΝΔΙΑΦΕΡΟΝΤΟΣ Ή ΜΕ ΔΙΑΠΡΑΓΜΑΤΕΥΣΗ ΤΙΜΗΣ](https://data.gov.gr/dataset/diagwnismoi-prosklhseis-ekdhlwshs-endiaferontos-h-me-diapragmateysh-timhs) | Περιφέρεια Αττικής | no |
| [ΕΙΔΙΚΕΣ ΕΚΘΕΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΠΑΡΑΣΤΑΤΗ ΤΟΥ ΠΟΛΙΤΗ & ΤΗΣ ΕΠΙΧΕΙΡΗΣΗΣ](https://data.gov.gr/dataset/eidikes-ek8eseis-perifereiakoy-symparastath-toy-polith-and-ths-epixeirhshs) | Περιφέρεια Αττικής | no |
| [ΕΤΗΣΙΕΣ ΕΚΘΕΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΠΑΡΑΣΤΑΤΗ ΤΟΥ ΠΟΛΙΤΗ & ΤΗΣ ΕΠΙΧΕΙΡΗΣΗΣ](https://data.gov.gr/dataset/ethsies-ek8eseis-perifereiakoy-symparastath-toy-polith-and-ths-epixeirhshs) | Περιφέρεια Αττικής | no |
| [ΛΙΣΤΕΣ ΑΝΑΜΟΝΗΣ ΕΙΔΙΚΕΥΣΗΣ ΙΑΤΡΩΝ](https://data.gov.gr/dataset/listes-anamonhs-eidikeyshs-iatrwn) | Περιφέρεια Αττικής | no |
| [ΜΕΤΑΦΟΡΑ ΜΑΘΗΤΩΝ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/metafora-ma8htwn-perifereias-attikhs) | Περιφέρεια Αττικής | no |
| [ΜΕΤΑΦΡΑΣΜΕΝΑ ΔΕΛΤΙΑ ΤΥΠΟΥ](https://data.gov.gr/dataset/metafrasmena-deltia-typoy) | Περιφέρεια Αττικής | no |
| [ΜΗΤΡΩΟ ΘΕΡΜΑΙΝΟΜΕΝΩΝ ΧΩΡΩΝ](https://data.gov.gr/dataset/mhtrwo-8ermainomenwn-xwrwn) | Περιφέρεια Αττικής | no |
| [ΣΥΝΕΔΡΙΑΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΚΟΥ ΣΥΜΒΟΥΛΙΟΥ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/synedriaseis-perifereiakoy-symboylioy-perifereias-attikhs) | Περιφέρεια Αττικής | no |
| [ΗΜΕΡΟΛΟΓΙΟ-ΛΙΑΝΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-__) | Περιφέρεια Κεντρικής Μακεδονίας | no |
| [ΗΜΕΡΟΛΟΓΙΟ-ΛΙΑΝΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2026) | Περιφέρεια Κεντρικής Μακεδονίας | yes, identifier 92b071bf-bbdb-47d6-ac21-4a016a6c0bcb |
| [ΗΜΕΡΟΛΟΓΙΟ-ΧΟΝΔΡΙΚΩΝ-ΤΙΜΩΝ ΚΑΥΣΙΜΩΝ](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-__-1) | Περιφέρεια Κεντρικής Μακεδονίας | no |
| [ΤΙΜΕΣ ΧΟΝΔΡΙΚΗΣ ΚΑΥΣΙΜΩΝ ΘΕΣΣΑΛΟΝΙΚΗΣ ΑΠΟ 2007 ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-2007-2026) | Περιφέρεια Κεντρικής Μακεδονίας | yes, identifier 765daa05-184e-4800-b7cb-6e84f12c11fe |
| [ΤΙΜΟΛΗΨΙΑ ΕΙΔΩΝ SUPER MARKET ΑΠΟ ΙΑΝΟΥΑΡΙΟ 2025 ΕΩΣ ΑΥΓΟΥΣΤΟ 2026](https://data.gov.gr/dataset/dcat-ap-raise-harvester-ttep1qepe1as-kevtp1kns-makedovias-super-market-2025-2026) | Περιφέρεια Κεντρικής Μακεδονίας | no |
| [Αντικειμενικός Προσδιορισμός Φορολογητέας Αξίας Ακινήτων - Διαγράμματα](https://data.gov.gr/dataset/antikeimenikos-prosdiorismos-forologhteas-a3ias-akinhtwn-diagrammata) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | no |
| [Αντικειμενικός Προσδιορισμός Φορολογητέας Αξίας Ακινήτων - Εγγραφα](https://data.gov.gr/dataset/antikeimenikos-prosdiorismos-forologhteas-a3ias-akinhtwn-eggrafa) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | no |
| [Απαλλοτριώσεις](https://data.gov.gr/dataset/attajjotp1woe1s) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | no |
| [Οδηγός Υποτροφιών / Βοηθημάτων / Βραβείων](https://data.gov.gr/dataset/https-www1-gsis-gr-gspp-dhpe-faces-adf-task-flow) | ΥΠΟΥΡΓΕΙΟ ΟΙΚΟΝΟΜΙΚΩΝ | no |

## The sample

| Score | First snapshot | Second snapshot alone | Proposed |
| --- | ---: | ---: | ---: |
| 2 | 33 | 33 | 33 |
| 1 | 3 | 3 | 3 |
| 0 | 0 | 0 | 0 |

| Dataset | Title | Address changed | First snapshot | Second snapshot alone | Proposed | Reason |
| --- | --- | --- | ---: | ---: | ---: | --- |
| S01 | [Γεωτεμάχια (όρια και ΚΑΕΚ) των περιοχών του "Λειτουργούντος Κτηματολογίου"](https://data.gov.gr/dataset/geotemachia-oria-kai-kaek-ton-periochon-toy-leitoyrgoyntos-ktimatologioy) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 13 uploaded on the portal |
| S02 | [Καλλικρατικοί Δήμοι](https://data.gov.gr/dataset/gis-ypen-wfd-wms-kallikratikoi_dimoi) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 6 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S03 | [Δρομολόγια Σταθερών Συγκοινωνιών (ΜΕΤΡΟ, ΗΣΑΠ, ΤΡΑΜ)](https://data.gov.gr/dataset/dromologia-statheron-sygkoinonion-metro-isap-tram) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S04 | [Σημεία Υδροληψίας της Γεωβάσης ΕΜΣΥ (Εθνικό Μητρώο Σημείων Υδροληψίας) - περιοχή Ανατολικής Μακεδονίας & Θράκης](https://data.gov.gr/dataset/simeia-ydrolipsias-tis-geovasis-emsy-ethniko-mitroo-simeion-ydrolipsias-periochi-anatolikis-makedoni) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 4 uploaded on the portal |
| S05 | [Λίστα με Μονάδες Φροντίδας Ηλικιωμένων](https://data.gov.gr/dataset/attica-43-lista-me-monades-frontidas-hlikiwmenwn) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 at a plain address on another site; record created again under the same name, at the same address: 2 (rule b, no change of the score) |
| S06 | [Τροχαία ατυχήματα](https://data.gov.gr/dataset/troxaia-atyxhmata) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 12 uploaded on the portal |
| S07 | [Διαχείριση Στοιχείων Παραγωγής Νωπού Γάλακτος](https://data.gov.gr/dataset/diacheirisi-stoicheion-paragogis-nopoy-galaktos) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 in a DataStore table of the portal |
| S08 | ["ΑΡΙΘΜΟΣ ΕΚΠΑΙΔΕΥΤΙΚΩΝ ΔΗΜΟΣΙΑΣ ΔΕΥΤΕΡΟΒΑΘΜΙΑΣ ΕΚΠΑΙΔΕΥΣΗΣ, ΑΝΑ ΕΙΔΙΚΟΤΗΤΑ ΚΑΙ ΣΧΕΣΗ ΕΡΓΑΣΙΑΣ, ΑΝΑ ΠΕΡΙΦΕΡΕΙΑΚΗ ΔΙΕΥΘΥΝΣΗ ΕΚΠΑΙΔΕΥΣΗΣ ΓΙΑ ΤΟ ΣΧΟΛΙΚΟ ΕΤΟΣ 2024-2025 "](https://data.gov.gr/dataset/arithmos-ekpaideytikon-deyterovathmia-eidikotita-schesi-ergasias-2025) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S09 | [Λίστα αναμονής ιατρών για ειδίκευση στα νοσοκομεία Αττικής](https://data.gov.gr/dataset/attica-92-lista-anamonhs-iatrwn-gia-eidikeysh-sta-nosokomeia-attikhs-2020) | yes | 1 | 1 | 1 | every resource through a changing address: 6 with a token, ticket or session parameter; confirmed by the comparison of 2026-10-24 and 2026-11-25 (record created again under the same name, at a new address: 6; rule a) |
| S10 | [ΕΝΑΡΜΟΝΙΣΜΕΝΟΣ ΔΕΙΚΤΗΣ ΤΙΜΩΝ ΚΑΤΑΝΑΛΩΤΗ (ΕνΔΤΚ)](https://data.gov.gr/dataset/enarmonismenos-deiktis-timon-katanaloti-endtk) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S11 | [Δρομολόγια Οδικών Συγκοινωνιών (Λεωφορεία, Τρόλεϊ)](https://data.gov.gr/dataset/dromologia-odikon-sygkoinonion-leoforeia-trolei) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S12 | [Δεδομένα αστικών συγκοινωνιών Π.Ε. Θεσσαλονίκης](https://data.gov.gr/dataset/dedomena-astikon-sygkoinonion-p-e-thessalonikis) | no | 1 | 1 | 1 | no address changed between 2026-10-24 and 2026-11-25; address missing on 1 of 13 resources: 12 uploaded on the portal, 1 without an address; resource added: 2 |
| S13 | [Σύνολα Δεδομένων Οργανισμού Αστικών Συγκοινωνιών - GTFS](https://data.gov.gr/dataset/oasth-gtfs) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S14 | [Υπηρεσίες Δήμου Πατρέων](https://data.gov.gr/dataset/ypiresies-dimoy-patreon) | no | 1 | 1 | 1 | no address changed between 2026-10-24 and 2026-11-25; address missing on 1 of 132 resources: 131 uploaded on the portal, 1 without an address |
| S15 | [ΧΩΡΟΙ - ΘΕΣΕΙΣ ΣΤΑΘΜΕΥΣΗΣ](https://data.gov.gr/dataset/https-www-nafpaktos-gr-el-prosvasi) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 3 uploaded on the portal |
| S16 | [Θεσμοθετημένες περιοχές NATURA 2000](https://data.gov.gr/dataset/thesmothetimenes-perioches-natura-2000) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S17 | [Σταθμοί Παραγωγής Ηλεκτρικής Ενέργειας από ΑΠΕ](https://data.gov.gr/dataset/apd-kritis-harv2-__) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 at a plain address on another site; record created again under the same name, at the same address: 2 (rule b, no change of the score) |
| S18 | [Κάλυψη γης - Μεταβολές Corine Land Cover 2012 - 2018](https://data.gov.gr/dataset/gis-syros-ermoupolis-wms-syros-lcv_pol_corine_land_cover_2012_2018) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 6 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S19 | [Μετεωρολογικά Δεδομένα σταθμού ΠΑΡΝΗΘΑ](https://data.gov.gr/dataset/emy-station-189) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S20 | [Ημερήσιες μετεωρολογικές παράμετροι για την περίοδο 2010-2023 από 54 μετεωρολογικούς σταθμούς](https://data.gov.gr/dataset/stations-data) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S21 | [Βροχομετρικά στοιχεία 56 σταθμών της Νήσου Κρήτης](https://data.gov.gr/dataset/apd-kritis-harv2-56) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 6 at a plain address on another site; record created again under the same name, at the same address: 6 (rule b, no change of the score) |
| S22 | [Προσωρινοί πίνακες κατάταξης - Γ.Πρ. 21487- 13-03-2024 - Έκδοση προσωρινού πίνακα κατάταξης επενδυτικών σχεδίων που υποβλήθηκαν προς υπαγωγή στο καθεστώς ενίσχυσης "Ενίσχυση Τουριστικών Επενδύσεων" (β΄ κύκλος) στο Υπουργείο Ανάπτυξης](https://data.gov.gr/dataset/prosorinoi-pinakes-katataxis-g-pr-21487-13-03-2024-ekdosi-prosorinoy-pinaka-katataxis-ependytikon-sc) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S23 | [Athens Business Open Data - STIRData model](https://data.gov.gr/dataset/athens-business-open-data-stirdata-model) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 at a plain address on another site |
| S24 | [ΑΠΟΦΑΣΕΙΣ ΕΓΚΡΙΣΗΣ ΠΕΡΙΒΑΛΛΟΝΤΙΚΩΝ ΟΡΩΝ (ΛΕΣΒΟΣ-ΛΗΜΝΟΣ)](https://data.gov.gr/dataset/apofaseis-egkrisis-perivallontikon-oron-lesvos-limnos) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 7 uploaded on the portal |
| S25 | [ΣΤΑΤΙΣΤΙΚΑ ΔΙΑΤΡΟΦΗΣ ΦΕΒΡΟΥΑΡΙΟΥ 2017](https://data.gov.gr/dataset/statistika-diatrofhs-febroyarioy-2017) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S26 | [ΣΤΑΤΙΣΤΙΚΑ ΙΧΘΥΟΣΚΑΛΑΣ ΘΕΣΣΑΛΟΝΙΚΗΣ ΜΑΡΤΙΟΣ 2020](https://data.gov.gr/dataset/statistika-ix8yoskalas-8essalonikhs-martios-2020) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 at a plain address on another site |
| S27 | [ΤΡΟΠΟΠΟΙΗΣΗ ΡΥΜΟΤΟΜΙΚΟΥ (ΦΕΚ 463/Δ/1998-07-03)](https://data.gov.gr/dataset/gis-agrinio-wms-only-agriniotrm-trm_ras_123107fs000463_1998_geo) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S28 | [Σχέδιο ΠΕ περιοχής Ατσαλένιο / Μωσαϊκό](https://data.gov.gr/dataset/gis-heraklion-wms-only-herakliopef-pef_ras_atsalenio_mosaic_geo) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S29 | [ΠΙΝΑΚΕΣ ΤΙΜΟΛΗΨΙΩΝ ΣΥΡΟΥ](https://data.gov.gr/dataset/pinakes-timolhpsiwn-syroy) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 uploaded on the portal |
| S30 | [Διάγραμμα Τροποποιήσεως του Ρυμοτομικού Σχεδίου της Πόλης Χανίων](https://data.gov.gr/dataset/gis-chania-wms-only-chaniatsp-tsp_ras_fek_2003_739_d_200_geo) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S31 | [ΠΡΟΓΡΑΜΜΑΤΙΚΕΣ ΣΥΜΒΑΣΕΙΣ ΠΕΡΙΦΕΡΕΙΑΣ ΑΤΤΙΚΗΣ](https://data.gov.gr/dataset/programmatikes-symbaseis-perifereias-attikhs) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 3 uploaded on the portal |
| S32 | [Περιβαλλοντικοί έλεγχοι έτους 2014 από τη Δ/νση Περιβάλλοντος & Χωρικού Σχεδιασμού Π.Δ.Ε.](https://data.gov.gr/dataset/periballontikoi-elegxoi-etoys-2014-apo-th-d-nsh-periballontos-and-xwrikoy-sxediasmoy-p-d-e) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 uploaded on the portal |
| S33 | [Διάγραμμα - ΦΕΚ 130/Δ/2001-02-21](https://data.gov.gr/dataset/gis-maroussi-wms-only-maroussirym-rym_015784fs000130_2001e) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
| S34 | [Αποθετήριο ΤΕΧΝΗ](https://data.gov.gr/dataset/ekt-searchculture-dataset-__-15) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 through a standard service request (WMS, WFS, OAI-PMH); record created again under the same name, at the same address: 1 (rule b, no change of the score) |
| S35 | [Συνεδριάσεις Επιτροπής Αθλητισμού & Παιδείας Περιφέρειας Αττικής](https://data.gov.gr/dataset/attica-443-synedriaseis-epitrophs-athlhtismoy-paideias-perifereias-attikhs) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 1 at a plain address on another site; record created again under the same name, at the same address: 1 (rule b, no change of the score) |
| S36 | [Διάγραμμα Τροποποίησης - T1936A404_69912_500_01](https://data.gov.gr/dataset/gis-heraklion-wms-only-herakliotsp-t1936a404_69912_500_01) | no | 2 | 2 | 2 | no address changed between 2026-10-24 and 2026-11-25; permanent identifier and stable addresses: 2 through a standard service request (WMS, WFS, OAI-PMH), 1 at a plain address on another site |
