# Practical test on S07: Croissant loading and retrieval

Dataset: S07, "Διαχείριση Στοιχείων Παραγωγής Νωπού Γάλακτος" (https://data.gov.gr/dataset/diacheirisi-stoicheion-paragogis-nopoy-galaktos). No value of a record is written here (DECISIONS.md #29, #43).

Libraries: mlcroissant 1.1.1, pandas 3.0.6, Python 3.13.18.

## 1. Loading through the Croissant description

- SHA-256 of the file equal to the one in the description: yes (e198b14325e6...).
- Records loaded: 11490; rows of the file: 11490.
- Fields of the description: 18; declared types: Float 9, Integer 4, Text 5.
- Records with any difference from the file: 0; cells with a difference: 0.
- Seconds: 2.1.
- Warnings of the validation: 1: [Metadata(Διαχείριση Στοιχείων Παραγωγής Νωπού Γάλακτος)] Property "http://mlcommons.org/croissant/citeAs" is recommended, but does not exist..
- Errors: 0.

## 2. Chunks

- Chunks: 11490, one per record, in the form "Έτος: <year> | Μήνας ID: <number> | Μήνας: <name> | Περιφερειακή Ενότητα: <unit> | ... | Μέση τιμή Συμβατικό (€/Kg): <price>", with the 18 columns of the description.

## 3. Questions

BM25 (k1 1.5, b 0.75); a tie counts against the record; words cut to 4 letters in the third setting.

| Question | Kind | As is | No accents | No accents, 4 letters |
| --- | --- | --- | --- | --- |
| P01 | one record | rank 418 | rank 11 | rank 1 |
| P02 | one record | rank 487 | rank 487 | rank 1 |
| P03 | one record | rank 1428 | rank 1428 | rank 1 |
| P04 | one record | rank 614 | rank 614 | rank 1 |
| P05 | one record | rank 411 | rank 411 | rank 1 |
| P06 | one record | rank 435 | rank 435 | rank 1 |
| P07 | one record | rank 335 | rank 335 | rank 1 |
| P08 | area not in the data | Dodecanese in the first 5: 1; other areas, same month and milk: 0 | Dodecanese in the first 5: 1; other areas, same month and milk: 0 | Dodecanese in the first 5: 0; other areas, same month and milk: 1 |
| P09 | several records | 0 of 51 in the first 5 | 0 of 51 in the first 5 | 5 of 51 in the first 5 |
| P10 | several records | 0 of 12 in the first 5 | 0 of 12 in the first 5 | 5 of 12 in the first 5 |

Questions about one record:
- as is: first 0 of 7; among the first 5 0 of 7.
- no accents: first 0 of 7; among the first 5 0 of 7.
- no accents, 4 letters: first 7 of 7; among the first 5 7 of 7.

## 4. Observations on the data (counts only)

- Rows: 11490; periods (year and month): 80; distinct values of the regional unit: 51; the Dodecanese appear as one value: yes.
- Rows where the total of producers differs from organic plus conventional: 2515 (total greater than the sum: 0).
- Rows where the total quantity differs from organic plus conventional: 0.
