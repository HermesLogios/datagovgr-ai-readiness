"""Tests of scripts/25_practical_test.py: text settings, BM25 order, ranks with ties, chunks and outputs without values."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "25_practical_test.py"
spec = importlib.util.spec_from_file_location("practical_test", SCRIPT)
practical_test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(practical_test)

FIELDS = [("c001", "Έτος", "sc:Integer"), ("c002", "Μήνας ID", "sc:Text"), ("c004", "Περιφερειακή Ενότητα", "sc:Text"),
          ("c006", "Είδος Γάλακτος", "sc:Text"), ("c008", "Ποσότητα Σύνολο (Kg)", "sc:Float")]


class TextSettingsTest(unittest.TestCase):
    def test_as_is_keeps_accents_and_endings(self):
        self.assertEqual(practical_test.tokens("Μάρτιος ΣΕΡΡΩΝ", "as is"), ["μάρτιος", "σερρων"])

    def test_no_accents_removes_accents_and_final_sigma(self):
        self.assertEqual(practical_test.tokens("Μάρτιος Σερρών", "no accents"), ["μαρτιοσ", "σερρων"])

    def test_four_letters_join_cases_of_the_same_word(self):
        question = practical_test.tokens("Λάρισα Μάρτιο", "no accents, 4 letters")
        data = practical_test.tokens("ΛΑΡΙΣΑΣ Μάρτιος", "no accents, 4 letters")
        self.assertEqual(question, data)

    def test_numbers_are_not_cut(self):
        self.assertEqual(practical_test.tokens("2024", "no accents, 4 letters"), ["2024"])


class RetrievalTest(unittest.TestCase):
    def test_document_with_all_words_ranks_first(self):
        documents = [["σερρ", "μαρτ", "2024"], ["σερρ", "απρι", "2024"], ["λαρι", "μαρτ", "2023"]]
        scores = practical_test.BM25(documents).scores(["σερρ", "μαρτ", "2024"])
        self.assertEqual(practical_test.top_positions(scores, 1), [0])

    def test_tie_counts_against_the_record(self):
        rank, ties = practical_test.rank_of([1.0, 1.0, 0.5], 1)
        self.assertEqual((rank, ties), (2, 1))

    def test_unique_best_score_has_rank_one(self):
        self.assertEqual(practical_test.rank_of([0.2, 3.0, 1.0], 1), (1, 0))


class ChunkAndOutputTest(unittest.TestCase):
    def setUp(self):
        self.record = {"records/c001": 2024, "records/c002": b"3", "records/c004": "ΣΕΡΡΩΝ".encode(),
                       "records/c006": "Πρόβειο".encode(), "records/c008": 987654.0}

    def test_chunk_holds_every_column_name_with_its_value(self):
        text = practical_test.chunk_text(self.record, FIELDS)
        self.assertEqual(text, "Έτος: 2024 | Μήνας ID: 3 | Περιφερειακή Ενότητα: ΣΕΡΡΩΝ | Είδος Γάλακτος: Πρόβειο | "
                               "Ποσότητα Σύνολο (Kg): 987654")

    def test_comparison_finds_a_changed_cell(self):
        rows = [{"Έτος": "2024", "Μήνας ID": "3", "Περιφερειακή Ενότητα": "ΣΕΡΡΩΝ", "Είδος Γάλακτος": "Πρόβειο",
                 "Ποσότητα Σύνολο (Kg)": "987655"}]
        result = practical_test.compare_with_file([self.record], rows, FIELDS)
        self.assertEqual((result["records_with_difference"], result["cells_with_difference"]), (1, 1))

    def test_outputs_hold_no_value_of_a_record(self):
        load = {"sha256_same": True, "sha256_found": "0" * 64, "fields": FIELDS, "warnings": [], "errors": [],
                "records": [self.record], "seconds": 0.1}
        comparison = {"records_compared": 1, "records_with_difference": 0, "cells_with_difference": 0,
                      "same_number": True}
        results = [{"id": "P01", "kind": "one record", "question": "q", "unit": "ΣΕΡΡΩΝ", "year": 2024, "month": 3,
                    "kind_of_milk": "Πρόβειο", "records_needed": 1, "rows": "7",
                    **{f"{label}_{name}": value for label in ("as_is", "no_accents", "no_accents_4_letters")
                       for name, value in (("rank", 1), ("ties", 0), ("hit_at_1", True), ("hit_at_5", True))}}]
        checks = {"rows": 1, "producers_total_differs": 0, "producers_total_greater": 0, "quantity_total_differs": 0,
                  "units": 1, "dodecanese_present": False, "periods": 1}
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            practical_test.write_outputs(out, load, comparison, results, checks, {"python": "3"}, 1)
            written = (out / "summary.md").read_text(encoding="utf-8") + (out / "questions.csv").read_text(encoding="utf-8")
        self.assertNotIn("987654", written)


if __name__ == "__main__":
    unittest.main()
