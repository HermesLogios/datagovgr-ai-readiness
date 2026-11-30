"""Tests of the parsers of scripts/20_mqa_reference.py on small copies of the formats of the sources: the lists of
data.europa.eu (RDF/XML), an EU vocabulary (RDF/XML and the CSV answer of SPARQL) and the IANA register (XML). No
request is sent."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_reference_script():
    spec = importlib.util.spec_from_file_location("mqa_reference", ROOT / "scripts" / "20_mqa_reference.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REF = load_reference_script()

FORMAT_LIST = b"""<?xml version="1.0" encoding="utf-8" ?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:edp="https://europeandataportal.eu/voc#">
    <rdf:Description rdf:about="http://publications.europa.eu/resource/authority/file-type/CSV">
      <edp:isMachineReadable rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">true</edp:isMachineReadable>
    </rdf:Description>
    <rdf:Description rdf:about="https://publications.europa.eu/resource/authority/file-type/TSV">
      <edp:isMachineReadable rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">true</edp:isMachineReadable>
    </rdf:Description>
    <rdf:Description rdf:about="http://publications.europa.eu/resource/authority/file-type/PDF">
      <edp:isMachineReadable rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">false</edp:isMachineReadable>
    </rdf:Description>
</rdf:RDF>"""

VOCABULARY = b"""<?xml version="1.0" encoding="utf-8"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:skos="http://www.w3.org/2004/02/skos/core#">
  <skos:ConceptScheme rdf:about="http://publications.europa.eu/resource/authority/licence"/>
  <skos:Concept rdf:about="http://publications.europa.eu/resource/authority/licence/CC_BY_4_0">
    <skos:inScheme rdf:resource="http://publications.europa.eu/resource/authority/licence"/>
    <skos:prefLabel xml:lang="el">Creative Commons</skos:prefLabel>
  </skos:Concept>
  <rdf:Description rdf:about="http://publications.europa.eu/resource/authority/licence/CC_BY_4_0">
    <skos:prefLabel xml:lang="en">Creative Commons Attribution 4.0 International</skos:prefLabel>
  </rdf:Description>
  <skos:Concept rdf:about="http://publications.europa.eu/resource/authority/licence/CC0">
    <skos:inScheme rdf:resource="http://publications.europa.eu/resource/authority/licence"/>
  </skos:Concept>
  <skos:Concept rdf:about="http://publications.europa.eu/resource/authority/language/ELL">
    <skos:inScheme rdf:resource="http://publications.europa.eu/resource/authority/language"/>
  </skos:Concept>
</rdf:RDF>"""

SPARQL_CSV = b'"uri","label_en"\n"http://publications.europa.eu/resource/authority/access-right/PUBLIC","public"\n' \
             b'"http://publications.europa.eu/resource/authority/access-right/RESTRICTED",""\n'

IANA_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<registry xmlns="http://www.iana.org/assignments" id="media-types">
  <title>Media Types</title>
  <registry id="application">
    <record><name>1d-interleaved-parityfec</name><file type="template">application/1d-interleaved-parityfec</file></record>
    <record><name>vnd.ms-excel</name></record>
  </registry>
  <registry id="text">
    <record><name>csv</name><file type="template">text/csv</file></record>
    <record><name>example - DEPRECATED</name></record>
  </registry>
</registry>"""


class FormatListTest(unittest.TestCase):
    def test_codes_marked_true(self):
        rows = REF.parse_format_list(FORMAT_LIST, "isMachineReadable")
        self.assertEqual([code for code, _ in rows], ["CSV", "TSV"])
        self.assertEqual(dict(rows)["TSV"], "https://publications.europa.eu/resource/authority/file-type/TSV")

    def test_other_mark_gives_nothing(self):
        self.assertEqual(REF.parse_format_list(FORMAT_LIST, "isNonProprietary"), [])

    def test_expected_hashes_are_sha256(self):
        for _, _, _, digest, count in REF.FORMAT_LISTS:
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
            self.assertGreater(count, 0)


class VocabularyTest(unittest.TestCase):
    def test_concepts_of_the_scheme_with_labels_from_any_node(self):
        rows = REF.parse_vocabulary_rdf(VOCABULARY, "http://publications.europa.eu/resource/authority/licence")
        self.assertEqual(rows, [
            ("CC0", "", "http://publications.europa.eu/resource/authority/licence/CC0"),
            ("CC_BY_4_0", "Creative Commons Attribution 4.0 International",
             "http://publications.europa.eu/resource/authority/licence/CC_BY_4_0"),
        ])

    def test_csv_answer_of_sparql(self):
        rows = REF.parse_vocabulary_csv(SPARQL_CSV)
        self.assertEqual([code for code, _, _ in rows], ["PUBLIC", "RESTRICTED"])
        self.assertEqual(rows[0][1], "public")


class IanaTest(unittest.TestCase):
    def test_media_types_of_the_register(self):
        rows = REF.parse_iana(IANA_XML)
        self.assertEqual(rows, [("application/1d-interleaved-parityfec", "application"),
                                ("application/vnd.ms-excel", "application"),
                                ("text/csv", "text"),
                                ("text/example", "text")])


if __name__ == "__main__":
    unittest.main()
