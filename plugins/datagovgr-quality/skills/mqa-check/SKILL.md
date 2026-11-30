---
name: mqa-check
description: Computes the Metadata Quality Assessment (MQA) score of data.europa.eu, 0 to 7.5, for a dataset or a whole catalogue of the Greek open data portal data.gov.gr, and explains which metadata fields would raise it. Use whenever the user names a data.gov.gr dataset (name, identifier or address), attaches a package_show or package_search reply or a catalogue snapshot, or asks about the MQA, the metadata quality, the DCAT-AP completeness or the data.europa.eu rating of data.gov.gr data, also in Greek (βαθμός MQA, ποιότητα μεταδεδομένων, αξιολόγηση συνόλου του data.gov.gr), even when the word MQA is not used.
license: EUPL-1.2
compatibility: Requires Python 3.10 or later (standard library only). Reading a record straight from data.gov.gr needs network access to that host; without it the record is given as a file.
metadata:
  version: "1.0.0"
  source: https://github.com/HermesLogios/datagovgr-ai-readiness
allowed-tools: Bash(python:*) Bash(python3:*) Read
---

# MQA check for data.gov.gr

The score is computed by code, never estimated. `scripts/mqa_check.py` applies the current MQA methodology of data.europa.eu to what the DCAT-AP export of data.gov.gr writes for a record: data.europa.eu reads that export, so a field that the export does not write earns nothing, whatever the record holds. The same engine (`scripts/mqa.py`) produced the scores of the study in the repository, checked against the values of data.europa.eu for 22,667 records. Reading scores off the metadata by eye gives different numbers, so always run the script and report its numbers as they are.

## Steps

1. Find the input.
   - A name, identifier or address of a record of data.gov.gr: pass it to the script, which reads the record from the catalogue API of the portal.
   - An attached file: a reply of `package_show` or `package_search`, a record, a list of records (`.json`), or a catalogue snapshot (`.jsonl`, `.jsonl.gz`): pass it with `--file`.
   - Neither: ask which dataset of data.gov.gr is meant.

2. Run the script from this skill's folder.

   ```bash
   python scripts/mqa_check.py <name, identifier or address>
   python scripts/mqa_check.py --file <file>
   python scripts/mqa_check.py <name> --file <snapshot>
   python scripts/mqa_check.py --file <snapshot> --catalogue --csv scores.csv
   ```

   `--format json` gives the same result as data; `--out <file>` writes it to a file. Exit code 1 comes with one line that says what is wrong.

3. If the portal cannot be reached (the error starts with "no usable answer"), the environment has no network access to data.gov.gr. Do not guess the record. Either fetch `https://data.gov.gr/api/3/action/package_show?id=<name>` with a web tool, save the reply unchanged to a file and pass it with `--file`, or ask the user to open that address in a browser, save the page and attach it.

4. Answer in the language of the user, from the output of the script only.
   - Lead with the final score, its band and the three parts (dataset, distributions, data services).
   - Then the rows of "What would raise the score", largest gain first, naming the field of the portal to fill.
   - Then the notes that the script prints. They explain where data.europa.eu can show a different number.
   - For a catalogue: the catalogue score, the bands, the scores by kind of record, and the indicators with the lowest coverage. Offer the table of `--csv` as a file.

## What to say and what not to say

- The score describes the metadata, not the data: a dataset can score high and still hold files that are hard to reuse. Say so when the user reads the score as the quality of the data.
- data.europa.eu tests every address with a request on the day of its measurement. The script takes the result of the link checker of the portal from the record, so an accessibility test can differ in either direction; in the study the final score was the same for 55.7% of the records and most other differences came from these tests. Present a difference from data.europa.eu as expected for that reason, not as an error of either side.
- Five indicators are never written by the export (Related resource, Identifier (ADMS) and Provenance of the dataset; Documentation and Status of the distributions). No publisher can raise them; they are a matter for the portal, so keep them out of advice to a publisher.
- Do not reproduce records of a dataset that appears to hold personal data, and do not print contact e-mail addresses from a record; the score needs neither.

## Reference files

Read these only when the question needs them.

- `references/indicators.md`: the 56 indicators with property, weight and the names to use in Greek. Read it before answering in Greek, so that the terms are consistent.
- `references/mapping.md`: what the export writes for every field, the rules of the measurement, the evidence for each rule and the counts in the catalogue. Read it when the user asks why an indicator is or is not met, or disputes a score.
- The `.csv` files are the vocabularies that the script reads (EU file types, licences and access rights, IANA media types, the machine-readable and non-proprietary formats of data.europa.eu, the format conversions of the export). They are data for the script; open one only to check a specific value, for example whether a licence address is a concept of the EU vocabulary.

## Example

Input: "Τι βαθμό MQA έχει το https://data.gov.gr/dataset/troxaia-atyxhmata και πώς ανεβαίνει;"

Run `python scripts/mqa_check.py https://data.gov.gr/dataset/troxaia-atyxhmata`, then answer in Greek: the final score and band, the three parts, the two or three fields with the largest gain, and the note about the accessibility tests if a test did not pass.
