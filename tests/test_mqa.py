"""Tests of aiready/mqa.py: the weights of the methodology, the reading of the reference lists, the mapping of a record
of the portal to the properties of its DCAT-AP export (criteria/mqa_mapping.md), the accessibility tests, the data
services of the distributions, the final score of a dataset and the summary of a catalogue."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from aiready import mqa

ROOT = Path(__file__).resolve().parents[1]
LICENCE = "http://publications.europa.eu/resource/authority/licence/CC_BY_4_0"
PUBLIC = "http://publications.europa.eu/resource/authority/access-right/PUBLIC"
CSV_MEDIA = "https://www.iana.org/assignments/media-types/text/csv"
FILE_URL = "https://example.org/files/figures.csv"

REFERENCE = mqa.Reference(
    file_types=frozenset({"CSV", "XLSX", "SHP", "WMS_SRVC", "WFS_SRVC", "TIFF", "GZIP", "MARKDOWN", "GPKG", "REST",
                          "PDF", "ZIP"}),
    synonyms={"WMS": "WMS_SRVC", "WFS": "WFS_SRVC", "SHAPE-ZIP": "SHP", "SHP ZIP": "SHP", "TIF": "TIFF", "GZ": "GZIP",
              "MD": "MARKDOWN", "GEOPACKAGE": "GPKG"},
    machine_readable=frozenset({"CSV", "XLSX", "SHP"}),
    non_proprietary=frozenset({"CSV", "TIFF", "ZIP"}),
    licences=frozenset({LICENCE}),
    access_rights=frozenset({PUBLIC}),
    media_types=frozenset({"text/csv", "application/zip", "application/vnd.rar"}),
)


def full_resource(**changes):
    """A distribution that meets every indicator that the export can write (7.0 of 7.5)."""
    resource = {
        "id": "r1",
        "name": "Figures",
        "description": "Monthly figures",
        "url": FILE_URL,
        "access_url": FILE_URL,
        "download_url": FILE_URL,
        "format": "CSV",
        "mimetype": CSV_MEDIA,
        "size": 1024,
        "license": LICENCE,
        "rights": "Attribution",
        "archiver": {"is_broken": False},
    }
    resource.update(changes)
    return resource


def usual_record(**changes):
    """A dataset with the usual properties, without contact point and legislation: 2 + 2.5 + 1.5 = 6.0."""
    record = {
        "id": "d1",
        "name": "figures",
        "type": "dataset",
        "title": "Figures",
        "notes": "Monthly figures of the service",
        "tags": [{"name": "figures"}],
        "theme": ["http://publications.europa.eu/resource/authority/data-theme/ECON"],
        "spatial_coverage": [{"text": "Greece", "uri": "https://sws.geonames.org/390903/"}],
        "temporal_coverage": [{"start": "2020-01-01", "end": "2025-12-31"}],
        "organization": {"id": "o1", "name": "service"},
        "access_rights": PUBLIC,
        "resources": [],
    }
    record.update(changes)
    return record


class WeightsTest(unittest.TestCase):
    def test_every_class_sums_to_the_maximum(self):
        for name, definitions in mqa.CLASSES.items():
            with self.subTest(name=name):
                self.assertEqual(sum(item.weight for item in definitions), mqa.MAXIMUM)

    def test_number_of_indicators(self):
        self.assertEqual([len(mqa.CLASSES[name]) for name in ("dataset", "distribution", "data service")], [18, 20, 18])

    def test_keys_are_unique_within_a_class(self):
        for definitions in mqa.CLASSES.values():
            keys = [item.key for item in definitions]
            self.assertEqual(len(keys), len(set(keys)))

    def test_bands(self):
        self.assertEqual([mqa.band(value) for value in (0.0, 2.49, 2.5, 4.99, 5.0, 7.5)],
                         ["Sufficient", "Sufficient", "Good", "Good", "Excellent", "Excellent"])


class ReferenceTest(unittest.TestCase):
    def write(self, folder, name, header, rows):
        with open(folder / name, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)

    def test_reads_every_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.write(folder, "eu_file_type.csv", ["code", "label_en", "uri"], [["CSV", "CSV", "u"], ["wms_srvc", "WMS", "u"]])
            self.write(folder, "mqa_machine_readable.csv", ["code", "uri"], [["CSV", "u"]])
            self.write(folder, "mqa_non_proprietary.csv", ["code", "uri"], [["CSV", "u"]])
            self.write(folder, "eu_licence.csv", ["code", "label_en", "uri"], [["CC_BY_4_0", "CC BY 4.0", LICENCE]])
            self.write(folder, "eu_access_right.csv", ["code", "label_en", "uri"], [["PUBLIC", "public", PUBLIC]])
            self.write(folder, "iana_media_types.csv", ["media_type", "registry"], [["Text/CSV", "text"]])
            self.write(folder, "map.csv", ["value", "written_as", "export", "kind", "evidence_dataset", "checked"],
                       [["WMS", "WMS", "WMS_SRVC", "synonym", "x", "d"], ["ASHX", "ASHX", "text", "text", "y", "d"]])
            reference = mqa.load_reference(folder, folder / "map.csv")
        self.assertEqual(reference.file_types, {"CSV", "WMS_SRVC"})
        self.assertEqual(reference.synonyms, {"WMS": "WMS_SRVC"})
        self.assertEqual(reference.licences, {LICENCE})
        self.assertEqual(reference.media_types, {"text/csv"})

    def test_missing_list_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError) as caught:
                mqa.load_reference(Path(tmp), Path(tmp) / "map.csv")
        self.assertIn("eu_licence.csv", str(caught.exception))

    def test_format_mapping_of_the_repository_has_the_eight_conversions(self):
        with open(ROOT / "criteria" / "mqa_format_mapping.csv", encoding="utf-8-sig", newline="") as handle:
            rows = [row for row in csv.DictReader(handle) if row["kind"] == "synonym"]
        self.assertEqual({row["value"]: row["export"] for row in rows}, REFERENCE.synonyms)


class DatasetNodeTest(unittest.TestCase):
    def node(self, options=None, **changes):
        return mqa.assess_dataset_node(usual_record(**changes), REFERENCE, options or mqa.Options())

    def test_usual_record_scores_six(self):
        self.assertEqual(self.node().score, 6.0)

    def test_publisher_from_the_organisation_when_the_field_is_absent(self):
        self.assertTrue(self.node().indicators["publisher"])

    def test_publisher_field_with_only_empty_values_writes_nothing(self):
        empty = [{"name": "", "email": "", "uri": "", "url": "", "type": "", "identifier": "", "description": ""}]
        self.assertFalse(self.node(publisher=empty).indicators["publisher"])

    def test_publisher_field_with_a_value(self):
        self.assertTrue(self.node(publisher=[{"name": "Service", "email": ""}]).indicators["publisher"])

    def test_contact_point_needs_a_value(self):
        self.assertFalse(self.node(contact=[{"name": "", "email": ""}]).indicators["contact_point"])
        self.assertTrue(self.node(contact=[{"name": "", "email": "info@example.org"}]).indicators["contact_point"])

    def test_description_of_spaces_counts_as_set_by_default(self):
        self.assertTrue(self.node(notes="   ").indicators["description"])
        self.assertFalse(self.node(mqa.Options(blank_is_set=False), notes="   ").indicators["description"])
        self.assertFalse(self.node(notes="").indicators["description"])

    def test_empty_structures_are_not_written(self):
        node = self.node(spatial_coverage=[{"text": "", "uri": "", "bbox": ""}], tags=[], theme=[],
                         applicable_legislation=[])
        for key in ("spatial", "keyword", "theme", "legislation"):
            self.assertFalse(node.indicators[key], key)

    def test_legislation_as_text_counts(self):
        self.assertTrue(self.node(applicable_legislation=["Law 4727/2020"]).indicators["legislation"])

    def test_access_rights_and_vocabulary(self):
        self.assertTrue(self.node().indicators["access_rights_vocabulary"])
        node = self.node(access_rights="public")
        self.assertTrue(node.indicators["access_rights"])
        self.assertFalse(node.indicators["access_rights_vocabulary"])
        self.assertFalse(self.node(access_rights="").indicators["access_rights"])

    def test_properties_never_written(self):
        node = self.node()
        for key in ("relation", "adms_identifier", "provenance"):
            self.assertFalse(node.indicators[key], key)
        for key in ("identifier", "landing_page", "modified", "issued"):
            self.assertTrue(node.indicators[key], key)


class FormatTest(unittest.TestCase):
    def kind(self, value, mimetype="", options=None):
        return mqa.exported_format({"format": value, "mimetype": mimetype}, REFERENCE, options or mqa.Options())

    def test_code_without_regard_to_case_and_leading_dot(self):
        self.assertEqual(self.kind("csv"), ("code", "CSV"))
        self.assertEqual(self.kind(".xlsx"), ("code", "XLSX"))

    def test_conversions_of_the_export(self):
        self.assertEqual(self.kind("WMS"), ("code", "WMS_SRVC"))
        self.assertEqual(self.kind("shape-zip"), ("code", "SHP"))
        self.assertEqual(self.kind("shp zip"), ("code", "SHP"))
        self.assertEqual(self.kind("GeoPackage"), ("code", "GPKG"))

    def test_conversions_can_be_switched_off(self):
        self.assertEqual(self.kind("WMS", options=mqa.Options(format_synonyms=False)), ("text", "WMS"))

    def test_labels_of_the_vocabulary_are_not_used(self):
        self.assertEqual(self.kind("Esri REST"), ("text", "Esri REST"))

    def test_media_type_in_the_format_field(self):
        self.assertEqual(self.kind("application/vnd.rar"), ("media type", "application/vnd.rar"))
        self.assertEqual(self.kind("text/markdown", mimetype="https://www.iana.org/assignments/media-types/text/markdown"),
                         ("text", "text/markdown"))

    def test_empty_format(self):
        self.assertEqual(self.kind("  "), ("none", ""))

    def test_media_type_from_the_format_field_when_no_mimetype(self):
        resource = {"format": "application/vnd.rar"}
        kind, value = mqa.exported_format(resource, REFERENCE, mqa.Options())
        self.assertEqual(mqa.exported_media_type(resource, kind, value), "application/vnd.rar")


class AddressTest(unittest.TestCase):
    def test_valid_addresses(self):
        for value in ("https://example.org/a.csv", "ftp://62.217.125.152:2121/data/", " https://example.org/x ",
                      "https://example.org/Αρχείο.csv"):
            self.assertTrue(mqa.valid_url(value), value)

    def test_invalid_addresses(self):
        for value in ("https://example.org/OPEN DATA/a.csv", "data.gov.gr/el/dataset/x", "dummy-value",
                      "https://example.org/<a>", "", None, "mailto:info@example.org"):
            self.assertFalse(mqa.valid_url(value), value)

    def test_accessibility_by_the_link_checker(self):
        options = mqa.Options()
        self.assertEqual(mqa.accessibility(FILE_URL, full_resource(), options), (True, mqa.BASIS_CHECKER))
        broken = full_resource(archiver={"is_broken": True})
        self.assertEqual(mqa.accessibility(FILE_URL, broken, options), (False, mqa.BASIS_CHECKER))

    def test_address_other_than_the_checked_one_has_no_check(self):
        resource = full_resource(url="https://example.org/other.csv")
        self.assertEqual(mqa.accessibility(FILE_URL, resource, mqa.Options()), (False, mqa.BASIS_NO_CHECK))
        unchecked = full_resource(archiver={"is_broken": None})
        self.assertEqual(mqa.accessibility(FILE_URL, unchecked, mqa.Options()), (False, mqa.BASIS_NO_CHECK))

    def test_page_of_the_dataset_on_the_portal(self):
        page = "https://data.gov.gr/el/dataset/figures"
        self.assertEqual(mqa.accessibility(page, full_resource(), mqa.Options()), (True, mqa.BASIS_PORTAL_PAGE))
        self.assertEqual(mqa.accessibility(page, full_resource(), mqa.Options(portal_page_accessible=False)),
                         (False, mqa.BASIS_NO_CHECK))

    def test_invalid_and_absent_addresses(self):
        self.assertEqual(mqa.accessibility("https://example.org/a b", full_resource(), mqa.Options()),
                         (False, mqa.BASIS_INVALID))
        self.assertEqual(mqa.accessibility("", full_resource(), mqa.Options()), (False, mqa.BASIS_ABSENT))


class DistributionTest(unittest.TestCase):
    def test_full_distribution_scores_seven(self):
        result = mqa.assess_distribution(full_resource(), REFERENCE, mqa.Options())
        self.assertEqual(result.score, 7.0)
        self.assertFalse(result.indicators["documentation"])
        self.assertFalse(result.indicators["status"])

    def test_text_format_scores_only_the_property(self):
        result = mqa.assess_distribution(full_resource(format="ASHX"), REFERENCE, mqa.Options())
        self.assertTrue(result.indicators["format"])
        for key in ("format_vocabulary", "non_proprietary", "machine_readable"):
            self.assertFalse(result.indicators[key], key)

    def test_size_zero_and_placeholder_one(self):
        self.assertFalse(mqa.assess_distribution(full_resource(size=0), REFERENCE, mqa.Options()).indicators["byte_size"])
        self.assertTrue(mqa.assess_distribution(full_resource(size=1), REFERENCE, mqa.Options()).indicators["byte_size"])

    def test_licence_outside_the_vocabulary(self):
        other = "http://publications.europa.eu/resource/authority/licence/CC_BY_1_0"
        result = mqa.assess_distribution(full_resource(license=other), REFERENCE, mqa.Options())
        self.assertTrue(result.indicators["license"])
        self.assertFalse(result.indicators["license_vocabulary"])

    def test_empty_text_written_through_its_translations(self):
        written = full_resource(description="", description_translated={"el": "", "en": ""}, name="",
                                name_translated={"el": "", "en": ""})
        result = mqa.assess_distribution(written, REFERENCE, mqa.Options())
        self.assertTrue(result.indicators["description"])
        self.assertTrue(result.indicators["title"])
        absent = mqa.assess_distribution(full_resource(description="", description_translated={}), REFERENCE,
                                         mqa.Options())
        self.assertFalse(absent.indicators["description"])

    def test_no_fallback_to_url_when_the_access_address_is_empty(self):
        result = mqa.assess_distribution(full_resource(access_url=""), REFERENCE, mqa.Options())
        self.assertFalse(result.indicators["access_url"])
        self.assertEqual(result.basis["access_url_test"], mqa.BASIS_ABSENT)

    def test_url_is_the_access_address_when_both_addresses_are_empty(self):
        resource = full_resource(access_url="", download_url=None)
        result = mqa.assess_distribution(resource, REFERENCE, mqa.Options())
        self.assertTrue(result.indicators["access_url"])
        self.assertTrue(result.indicators["access_url_test"])
        self.assertEqual(result.basis["access_url_test"], mqa.BASIS_CHECKER)
        self.assertFalse(result.indicators["download_url"])
        self.assertEqual(result.score, 6.5)
        off = mqa.assess_distribution(resource, REFERENCE, mqa.Options(access_url_fallback=False))
        self.assertFalse(off.indicators["access_url"])
        self.assertEqual(off.basis["access_url_test"], mqa.BASIS_ABSENT)


class RecordTest(unittest.TestCase):
    def test_example_of_the_card(self):
        """Dataset 6.0, distributions 5.0 and 4.0: (6.0 + 4.5) / 2 = 5.25."""
        five = full_resource(id="a", license="", rights="", mimetype="", size=None)
        four = full_resource(id="b", license="", rights="", mimetype="", size=None, description="",
                             archiver={"is_broken": True})
        result = mqa.assess_record(usual_record(resources=[five, four]), REFERENCE)
        self.assertEqual([item.score for item in result.distributions], [5.0, 4.0])
        self.assertEqual(result.final, 5.25)
        self.assertEqual(result.band, "Excellent")

    def test_bundle_of_the_portal_is_not_a_distribution(self):
        bundle = {"id": "z", "format": "ZIP", "downloadall_datapackage_hash": "abc", "url": "https://data.gov.gr/x.zip"}
        result = mqa.assess_record(usual_record(resources=[bundle]), REFERENCE)
        self.assertEqual(result.distributions, ())
        self.assertEqual(result.final, 6.0)
        self.assertFalse(result.excluded)

    def test_embedded_service_with_an_address_scores_zero(self):
        service = [{"uri": "https://example.org/service"}]
        resources = [full_resource(id="a", access_services=service), full_resource(id="b", access_services=service),
                     full_resource(id="c", access_services=[{"uri": ""}])]
        result = mqa.assess_record(usual_record(resources=resources), REFERENCE)
        self.assertEqual(len(result.services), 1)
        self.assertEqual(result.service_mean, 0.0)
        self.assertAlmostEqual(result.final, (6.0 + 7.0 + 0.0) / 3)
        ignored = mqa.assess_record(usual_record(resources=resources), REFERENCE, mqa.Options(embedded_services=False))
        self.assertEqual(ignored.services, ())
        self.assertAlmostEqual(ignored.final, (6.0 + 7.0) / 2)

    def test_data_service_and_decision_are_scored_as_datasets(self):
        service = mqa.assess_record(usual_record(type="data-service", endpoint_url=["https://example.org/api"]), REFERENCE)
        self.assertEqual((service.kind, service.final), ("data-service", 6.0))

    def test_deprecated_distributions_are_left_out(self):
        deprecated = full_resource(status="http://purl.org/adms/status/Deprecated")
        result = mqa.assess_record(usual_record(resources=[deprecated]), REFERENCE)
        self.assertTrue(result.excluded)
        self.assertEqual(result.distributions, ())


HVD_CATEGORY = ["http://data.europa.eu/bna/c_e1da4e07"]
DATA_SERVICE = {
    "id": "s1", "name": "city-api", "type": "data-service", "title": "City API", "notes": "Access to the data",
    "endpoint_url": ["https://example.org/api/3/action/datastore_search"], "documentation": ["https://example.org/docs"],
    "license": LICENCE, "tags": [{"name": "api"}], "access_rights": PUBLIC,
}
PORTAL_SERVICE_ADDRESS = "https://data.gov.gr/data-service/city-api"


class ServicesTest(unittest.TestCase):
    """The data services that the export writes for the distributions (rules zeta1 and zeta2)."""

    def services(self, result):
        return [(item.origin, item.score) for item in result.services]

    def test_resource_of_the_datastore_has_the_api_as_data_service(self):
        result = mqa.assess_record(usual_record(resources=[full_resource(datastore_active=True)]), REFERENCE)
        self.assertEqual(self.services(result), [(mqa.ORIGIN_DATASTORE, 2.25)])
        service = result.services[0]
        self.assertEqual(service.key, "https://data.gov.gr/dataset/d1/resource/r1/access-service")
        self.assertEqual(service.basis, {"endpoint_url_test": mqa.BASIS_NO_CHECK})
        for key in ("title", "description", "endpoint_url"):
            self.assertTrue(service.indicators[key], key)
        self.assertFalse(service.indicators["endpoint_url_test"])
        self.assertAlmostEqual(result.final, (6.0 + 7.0 + 2.25) / 3)

    def test_high_value_category_adds_licence_and_documentation(self):
        record = usual_record(hvd_category=HVD_CATEGORY, resources=[full_resource(datastore_active=True)])
        service = mqa.assess_record(record, REFERENCE).services[0]
        self.assertEqual(service.score, 3.0)
        for key in ("license", "license_vocabulary", "documentation"):
            self.assertTrue(service.indicators[key], key)

    def test_legislation_without_a_high_value_category_adds_nothing(self):
        record = usual_record(applicable_legislation=["http://data.europa.eu/eli/reg_impl/2023/138/oj"],
                              resources=[full_resource(datastore_active=True)])
        self.assertEqual(self.services(mqa.assess_record(record, REFERENCE)), [(mqa.ORIGIN_DATASTORE, 2.25)])

    def test_resource_outside_the_datastore_has_no_data_service(self):
        record = usual_record(resources=[full_resource(datastore_active=False, access_services=[{"uri": ""}])])
        self.assertEqual(mqa.assess_record(record, REFERENCE).services, ())

    def test_address_written_alone_takes_the_place_of_the_datastore(self):
        resource = full_resource(datastore_active=True, access_services=[{"uri": "https://example.org/home"}])
        result = mqa.assess_record(usual_record(resources=[resource]), REFERENCE)
        self.assertEqual(self.services(result), [(mqa.ORIGIN_ADDRESS, 0.0)])

    def test_address_of_a_data_service_of_the_portal(self):
        resource = full_resource(access_services=[{"uri": PORTAL_SERVICE_ADDRESS}])
        known = {"city-api": DATA_SERVICE}
        plain = mqa.assess_record(usual_record(resources=[resource]), REFERENCE, data_services=known)
        self.assertEqual(self.services(plain), [(mqa.ORIGIN_PORTAL_SERVICE, 2.25)])
        self.assertFalse(plain.services[0].indicators["keyword"])
        self.assertFalse(plain.services[0].indicators["access_rights"])
        high_value = mqa.assess_record(usual_record(hvd_category=HVD_CATEGORY, resources=[resource]), REFERENCE,
                                       data_services=known)
        self.assertEqual(self.services(high_value), [(mqa.ORIGIN_PORTAL_SERVICE, 3.0)])

    def test_unknown_data_service_counts_as_an_address_written_alone(self):
        resource = full_resource(access_services=[{"uri": PORTAL_SERVICE_ADDRESS}])
        result = mqa.assess_record(usual_record(resources=[resource]), REFERENCE)
        self.assertEqual(self.services(result), [(mqa.ORIGIN_ADDRESS, 0.0)])

    def test_data_service_without_documentation(self):
        known = {"city-api": dict(DATA_SERVICE, documentation=[])}
        resource = full_resource(access_services=[{"uri": "https://new.data.gov.gr/data-service/city-api/"}])
        result = mqa.assess_record(usual_record(hvd_category=HVD_CATEGORY, resources=[resource]), REFERENCE,
                                   data_services=known)
        self.assertEqual(self.services(result), [(mqa.ORIGIN_PORTAL_SERVICE, 2.75)])
        self.assertFalse(result.services[0].indicators["documentation"])

    def test_described_services_can_be_switched_off(self):
        resources = [full_resource(id="a", datastore_active=True),
                     full_resource(id="b", access_services=[{"uri": PORTAL_SERVICE_ADDRESS}])]
        result = mqa.assess_record(usual_record(resources=resources), REFERENCE, mqa.Options(described_services=False),
                                   data_services={"city-api": DATA_SERVICE})
        self.assertEqual([(item.origin, item.key) for item in result.services],
                         [(mqa.ORIGIN_ADDRESS, PORTAL_SERVICE_ADDRESS)])

    def test_catalogue_finds_the_data_services_of_the_portal(self):
        record = usual_record(resources=[full_resource(access_services=[{"uri": PORTAL_SERVICE_ADDRESS}])])
        results = mqa.assess_catalogue([record, DATA_SERVICE], REFERENCE)
        self.assertEqual(self.services(results[0]), [(mqa.ORIGIN_PORTAL_SERVICE, 2.25)])
        summary = mqa.summarise(results)
        self.assertEqual(summary["service_origins"][mqa.ORIGIN_PORTAL_SERVICE], {"services": 1, "records": 1})
        self.assertEqual(summary["service_origins"][mqa.ORIGIN_ADDRESS], {"services": 0, "records": 0})
        self.assertEqual(summary["service_test_bases"], {"endpoint_url_test": {mqa.BASIS_NO_CHECK: 1}})
        self.assertEqual(summary["coverage"]["data service"]["endpoint_url"]["met"], 1)


class CatalogueTest(unittest.TestCase):
    def test_summary(self):
        results = [mqa.assess_record(usual_record(name="a", resources=[full_resource()]), REFERENCE),
                   mqa.assess_record(usual_record(name="b", title="", notes=""), REFERENCE)]
        summary = mqa.summarise(results)
        self.assertEqual(summary["records"], 2)
        self.assertAlmostEqual(summary["catalogue_score"], ((6.0 + 7.0) / 2 + 4.0) / 2)
        self.assertEqual(summary["bands"], {"Excellent": 1, "Good": 1, "Sufficient": 0})
        self.assertEqual(summary["coverage"]["dataset"]["title"]["met"], 1)
        self.assertEqual(summary["coverage"]["distribution"]["access_url"], {"label": "Access URL", "weight": 1.0,
                                                                            "met": 1, "total": 1})
        self.assertEqual(summary["test_bases"]["access_url_test"], {mqa.BASIS_CHECKER: 1})


class ReadingTest(unittest.TestCase):
    def test_replies_of_the_api(self):
        record = usual_record()
        self.assertEqual(mqa.records_from_json({"success": True, "result": record}), [record])
        self.assertEqual(mqa.records_from_json({"success": True, "result": {"count": 1, "results": [record]}}), [record])
        self.assertEqual(mqa.records_from_json(record), [record])
        self.assertEqual(mqa.records_from_json([record, "x"]), [record])

    def test_read_records_of_a_json_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "figures.json"
            path.write_text(json.dumps({"success": True, "result": usual_record()}), encoding="utf-8")
            self.assertEqual([item["name"] for item in mqa.read_records(path)], ["figures"])

    def test_result_as_dict_is_json(self):
        result = mqa.assess_record(usual_record(resources=[full_resource()]), REFERENCE)
        data = json.loads(json.dumps(mqa.result_as_dict(result)))
        self.assertEqual(data["final"], 6.5)
        self.assertEqual(data["distributions"][0]["format"], {"kind": "code", "value": "CSV"})

    def test_result_as_dict_names_the_origin_of_a_data_service(self):
        result = mqa.assess_record(usual_record(resources=[full_resource(datastore_active=True)]), REFERENCE)
        data = json.loads(json.dumps(mqa.result_as_dict(result)))
        self.assertEqual(data["services"][0]["origin"], mqa.ORIGIN_DATASTORE)
        self.assertEqual(data["services"][0]["tests"], {"endpoint_url_test": mqa.BASIS_NO_CHECK})


if __name__ == "__main__":
    unittest.main()
