# Indicators of the MQA

The 56 indicators of the current methodology of data.europa.eu (https://data.europa.eu/mqa/methodology), as `scripts/mqa.py` defines them, with the names to use in Greek. Each class scores the weights of the indicators it meets, at most 7.5. What the export of data.gov.gr writes for each indicator is in `mapping.md`.

Bands of the final score: Excellent (Εξαιρετική) from 5.0, Good (Καλή) from 2.5, Sufficient (Επαρκής) from 0.0.

## Dataset

| Key | Indicator | Property | Weight | Greek |
| --- | --- | --- | --- | --- |
| `title` | Title | dct:title | 1.0 | Τίτλος |
| `description` | Description | dct:description | 1.0 | Περιγραφή |
| `keyword` | Keyword usage | dcat:keyword | 0.5 | Λέξεις-κλειδιά |
| `theme` | Categories | dcat:theme | 0.5 | Κατηγορίες (θέμα) |
| `spatial` | Geo search | dct:spatial | 0.5 | Χωρική κάλυψη |
| `temporal` | Temporal coverage | dct:temporal | 0.5 | Χρονική κάλυψη |
| `modified` | Modification date | dct:modified | 0.25 | Ημερομηνία τροποποίησης |
| `issued` | Date of issue | dct:issued | 0.25 | Ημερομηνία έκδοσης |
| `relation` | Related resource | dct:relation | 0.25 | Σχετικός πόρος |
| `legislation` | Applicable legislation | dcatap:applicableLegislation | 0.25 | Εφαρμοστέα νομοθεσία |
| `identifier` | Identifier | dct:identifier | 0.25 | Αναγνωριστικό |
| `landing_page` | Landing page | dcat:landingPage | 0.25 | Σελίδα του συνόλου |
| `adms_identifier` | Identifier (ADMS) | adms:identifier | 0.25 | Αναγνωριστικό (ADMS) |
| `publisher` | Publisher | dct:publisher | 0.5 | Εκδότης |
| `contact_point` | Contact point | dcat:contactPoint | 0.5 | Σημείο επικοινωνίας |
| `access_rights_vocabulary` | Access rights vocabulary | dct:accessRights | 0.25 | Λεξιλόγιο δικαιωμάτων πρόσβασης |
| `access_rights` | Access rights | dct:accessRights | 0.25 | Δικαιώματα πρόσβασης |
| `provenance` | Provenance | dct:provenance | 0.25 | Προέλευση |

## Distribution

| Key | Indicator | Property | Weight | Greek |
| --- | --- | --- | --- | --- |
| `description` | Description | dct:description | 0.5 | Περιγραφή |
| `title` | Title | dct:title | 0.25 | Τίτλος |
| `issued` | Date of issue | dct:issued | 0.25 | Ημερομηνία έκδοσης |
| `modified` | Modification date | dct:modified | 0.25 | Ημερομηνία τροποποίησης |
| `access_url` | Access URL | dcat:accessURL | 1.0 | Διεύθυνση πρόσβασης |
| `format` | Format | dct:format | 0.5 | Μορφή |
| `access_url_test` | Access URL accessibility test | dcat:accessURL | 0.25 | Έλεγχος διεύθυνσης πρόσβασης |
| `download_url` | Download URL | dcat:downloadURL | 0.25 | Διεύθυνση λήψης |
| `download_url_test` | Download URL accessibility test | dcat:downloadURL | 0.25 | Έλεγχος διεύθυνσης λήψης |
| `media_type` | Media type | dcat:mediaType | 0.25 | Τύπος μέσου (media type) |
| `byte_size` | File size | dcat:byteSize | 0.25 | Μέγεθος αρχείου |
| `format_vocabulary` | Format from vocabulary | dct:format | 0.5 | Μορφή από λεξιλόγιο |
| `non_proprietary` | Non-proprietary | dct:format | 0.5 | Μη ιδιόκτητη μορφή |
| `machine_readable` | Machine readable | dct:format | 0.5 | Μηχαναγνώσιμη μορφή |
| `media_type_vocabulary` | Media type from vocabulary | dcat:mediaType | 0.25 | Τύπος μέσου από λεξιλόγιο |
| `license` | License information | dct:license | 0.5 | Άδεια |
| `license_vocabulary` | License vocabulary | dct:license | 0.5 | Άδεια από λεξιλόγιο |
| `rights` | Rights | dct:rights | 0.25 | Δικαιώματα |
| `documentation` | Documentation | foaf:page | 0.25 | Τεκμηρίωση |
| `status` | Status | adms:status | 0.25 | Κατάσταση |

## Data service

| Key | Indicator | Property | Weight | Greek |
| --- | --- | --- | --- | --- |
| `title` | Title | dct:title | 1.0 | Τίτλος |
| `keyword` | Keyword usage | dcat:keyword | 0.5 | Λέξεις-κλειδιά |
| `theme` | Categories | dcat:theme | 0.5 | Κατηγορίες (θέμα) |
| `endpoint_url` | Endpoint URL | dcat:endpointURL | 1.0 | Διεύθυνση API (endpoint) |
| `endpoint_url_test` | Endpoint URL accessibility test | dcat:endpointURL | 0.25 | Έλεγχος διεύθυνσης API |
| `landing_page_test` | Landing page accessibility test | dcat:landingPage | 0.25 | Έλεγχος σελίδας |
| `format` | Format | dct:format | 0.25 | Μορφή |
| `landing_page` | Landing page | dcat:landingPage | 0.25 | Σελίδα |
| `format_vocabulary` | Format from vocabulary | dct:format | 0.25 | Μορφή από λεξιλόγιο |
| `conforms_to` | Conforms To | dct:conformsTo | 0.5 | Συμμόρφωση με πρότυπο |
| `endpoint_description` | Endpoint description | dcat:endpointDescription | 0.5 | Περιγραφή του API |
| `serves_dataset` | Serves dataset | dcat:servesDataset | 0.5 | Σύνολο που εξυπηρετεί |
| `publisher` | Publisher | dct:publisher | 0.5 | Εκδότης |
| `license` | License information | dct:license | 0.25 | Άδεια |
| `license_vocabulary` | License vocabulary | dct:license | 0.25 | Άδεια από λεξιλόγιο |
| `description` | Description | dct:description | 0.25 | Περιγραφή |
| `access_rights` | Access rights | dct:accessRights | 0.25 | Δικαιώματα πρόσβασης |
| `documentation` | Documentation | foaf:page | 0.25 | Τεκμηρίωση |
