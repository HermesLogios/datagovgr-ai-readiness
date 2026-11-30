"""Tests of the skill mqa-check of the plugin datagovgr-quality: the copies of the engine and of the reference lists
are identical to their sources, the archive for upload holds the skill folder, the manifests agree with each other,
and the command of the skill gives the scores of the engine from a file and from the catalogue API of the portal."""
import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from fake_portal import FakePortal, found_reply

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "datagovgr-quality"
SKILL = PLUGIN / "skills" / "mqa-check"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILD = load("build_skill", ROOT / "scripts" / "build_skill.py")
CHECK = load("mqa_check", SKILL / "scripts" / "mqa_check.py")
LICENCE = "http://publications.europa.eu/resource/authority/licence/CC_BY_4_0"


def record(name="figures", **changes):
    resource = {"id": "r1", "name": "Table", "description": "Yearly figures", "format": "CSV",
                "mimetype": "text/csv", "size": 2048, "license": LICENCE, "rights": "Open",
                "url": f"https://data.gov.gr/dataset/{name}/resource/r1/download/table.csv",
                "access_url": f"https://data.gov.gr/dataset/{name}",
                "download_url": f"https://data.gov.gr/dataset/{name}/resource/r1/download/table.csv",
                "archiver": {"is_broken": False}}
    data = {"id": "d1", "name": name, "type": "dataset", "title": "Figures", "notes": "Description",
            "tags": [{"name": "figures"}], "organization": {"id": "o1", "name": "office", "title": "Office"},
            "resources": [resource]}
    data.update(changes)
    return data


def run(arguments: list[str]) -> tuple[int, str, str]:
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        code = CHECK.main(arguments)
    return code, output.getvalue(), errors.getvalue()


class BuildTest(unittest.TestCase):
    def test_copies_and_archive_are_up_to_date(self):
        self.assertEqual(BUILD.check(), [])

    def test_engine_of_the_skill_is_the_engine_of_the_repository(self):
        self.assertEqual(BUILD.unix_lines((SKILL / "scripts" / "mqa.py").read_bytes()),
                         BUILD.unix_lines((ROOT / "aiready" / "mqa.py").read_bytes()))

    def test_line_ends_of_a_checkout_change_nothing(self):
        for name, content in BUILD.archive_contents(BUILD.ARCHIVE).items():
            self.assertNotIn(b"\r\n", content, name)
            self.assertEqual(BUILD.unix_lines(content.replace(b"\n", b"\r\n")), content, name)
        self.assertEqual(BUILD.archive_contents(BUILD.ARCHIVE), BUILD.packed_files())

    def test_archive_holds_one_folder_without_caches(self):
        names = list(BUILD.archive_contents(BUILD.ARCHIVE))
        self.assertIn("mqa-check/SKILL.md", names)
        self.assertEqual(sum(1 for name in names if name.endswith("SKILL.md")), 1)
        self.assertTrue(all(name.startswith("mqa-check/") and "\\" not in name for name in names))
        self.assertFalse(any("__pycache__" in name or name.endswith(".pyc") for name in names))

    def test_archive_depends_only_on_its_files(self):
        files = BUILD.skill_files()
        built = BUILD.archive_bytes(files)
        self.assertEqual(built, BUILD.archive_bytes(dict(reversed(list(files.items())))))
        for platform in ("win32", "linux", "darwin"):
            with mock.patch.object(sys, "platform", platform):
                self.assertEqual(BUILD.archive_bytes(files), built, platform)
        with zipfile.ZipFile(io.BytesIO(built)) as archive:
            for info in archive.infolist():
                self.assertEqual((info.compress_type, info.create_system, info.date_time, info.external_attr >> 16),
                                 (zipfile.ZIP_STORED, 3, BUILD.FIXED_DATE, 0o644), info.filename)

    def test_archive_with_the_same_files_is_left_as_it_is(self):
        files = BUILD.skill_files()
        other = io.BytesIO()
        with zipfile.ZipFile(other, "w", zipfile.ZIP_DEFLATED) as archive:
            for relative in sorted(files, reverse=True):
                archive.writestr(f"mqa-check/{relative}", files[relative])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mqa-check.zip"
            path.write_bytes(other.getvalue())
            with mock.patch.object(BUILD, "ARCHIVE", path):
                self.assertTrue(BUILD.archive_is_current())
            path.write_bytes(BUILD.archive_bytes({**files, "extra.txt": b"x"}))
            with mock.patch.object(BUILD, "ARCHIVE", path):
                self.assertFalse(BUILD.archive_is_current())

    def test_indicators_file_lists_every_indicator(self):
        text = (SKILL / "references" / "indicators.md").read_text(encoding="utf-8")
        for definitions in CHECK.mqa.CLASSES.values():
            for item in definitions:
                self.assertIn(f"| `{item.key}` | {item.label} | {item.prop} | {item.weight} |", text)


class ManifestTest(unittest.TestCase):
    def frontmatter(self) -> str:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        return text.split("---\n", 2)[1]

    def test_frontmatter_of_the_skill(self):
        front = self.frontmatter()
        name = re.search(r"^name: (.+)$", front, re.MULTILINE).group(1)
        description = re.search(r"^description: (.+)$", front, re.MULTILINE).group(1)
        self.assertEqual(name, SKILL.name)
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        # 500: the page of an uploaded skill shows the first 500 characters of its description.
        self.assertLessEqual(len(description.encode("utf-8")), 500)
        self.assertNotRegex(description, r"[<>]")
        keys = set(re.findall(r"^([a-z-]+):", front, re.MULTILINE))
        self.assertLessEqual(keys, {"name", "description", "license", "compatibility", "metadata", "allowed-tools"})

    def test_files_named_in_the_skill_exist(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for relative in set(re.findall(r"`((?:scripts|references)/[\w./-]+)`", text)):
            self.assertTrue((SKILL / relative).is_file(), relative)

    def test_plugin_and_marketplace_agree(self):
        plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entry, = market["plugins"]
        self.assertEqual(entry["name"], plugin["name"])
        self.assertEqual((ROOT / entry["source"]).resolve(), PLUGIN.resolve())
        self.assertRegex(plugin["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertIn(f'version: "{plugin["version"]}"', self.frontmatter())


class IdentifierTest(unittest.TestCase):
    def test_name_identifier_and_addresses(self):
        self.assertEqual(CHECK.parse_identifier(" Figures-2026 "), ("name", "figures-2026"))
        self.assertEqual(CHECK.parse_identifier("2D798CBC-AD9E-44B0-8BA0-B69E9A907F77"),
                         ("id", "2d798cbc-ad9e-44b0-8ba0-b69e9a907f77"))
        for address in ("https://data.gov.gr/dataset/figures", "data.gov.gr/el/dataset/figures/",
                        "https://data.gov.gr/dataset/figures.ttl", "https://data.gov.gr/dataset_series/figures",
                        "https://data.gov.gr/data-service/figures?x=1"):
            self.assertEqual(CHECK.parse_identifier(address), ("name", "figures"), address)

    def test_what_names_no_record(self):
        for text in ("", "https://example.org/dataset/figures", "https://data.gov.gr/about", "δεδομένα"):
            with self.assertRaises(CHECK.InputError):
                CHECK.parse_identifier(text)


class CommandTest(unittest.TestCase):
    def write(self, folder: str, data, name="reply.json") -> str:
        path = Path(folder) / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return str(path)

    def test_record_of_a_file_as_text_and_as_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, {"success": True, "result": record()})
            code, output, errors = run(["--file", path])
            self.assertEqual((code, errors), (0, ""))
            self.assertIn("| Final score (0 to 7.5) | 5.50, Excellent |", output)
            self.assertIn("Final score = (4.00 + 7.00) / 2", output)
            self.assertIn("| dataset | Contact point | contact | 1 of 1 | +0.250 |", output)
            self.assertNotIn("Provenance | ", output.split("## What would raise the score")[1].split("Each gain")[0])
            code, output, _ = run(["--file", path, "--format", "json"])
            data = json.loads(output)
            expected = CHECK.mqa.assess_record(record(), CHECK.mqa.load_reference())
            self.assertEqual((code, data["final"], data["band"]), (0, expected.final, "Excellent"))
            self.assertEqual(data["improvements"][0]["gain"], 0.25)

    def test_gains_add_up_to_the_score_that_fields_can_reach(self):
        result = CHECK.mqa.assess_record(record(), CHECK.mqa.load_reference())
        gain = sum(row["gain"] for row in CHECK.improvements(result))
        self.assertAlmostEqual(result.final + gain, (7.5 - 0.75 + 7.5 - 0.5) / 2)

    def test_record_and_catalogue_of_a_list(self):
        service = record("city-api", id="s1", type="data-service", resources=[],
                         endpoint_url=["https://example.org/api"])
        linked = record("linked", id="d2")
        linked["resources"][0]["access_services"] = [{"uri": "https://data.gov.gr/data-service/city-api"}]
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, [record(), linked, service])
            code, output, _ = run(["linked", "--file", path])
            self.assertEqual(code, 0)
            self.assertIn("| data service of the portal | 2.25 |", output)
            code, _, errors = run(["--file", path])
            self.assertEqual(code, 1)
            self.assertIn("holds 3 records", errors)
            table = Path(folder) / "scores.csv"
            code, output, _ = run(["--file", path, "--catalogue", "--csv", str(table)])
            self.assertEqual(code, 0)
            self.assertIn("| Records scored | 3 |", output)
            lines = table.read_text(encoding="utf-8-sig").splitlines()
            self.assertEqual(len(lines), 4)
            self.assertTrue(lines[0].startswith("name,id,kind,title,dataset_score"))

    def test_linked_data_service_missing_from_the_file_is_noted(self):
        linked = record("linked")
        linked["resources"][0]["access_services"] = [{"uri": "https://data.gov.gr/data-service/city-api"}]
        with tempfile.TemporaryDirectory() as folder:
            code, output, _ = run(["--file", self.write(folder, linked)])
        self.assertEqual(code, 0)
        self.assertIn("| access-service address | 0.00 |", output)
        self.assertIn("could not be read, counted as addresses written alone: city-api", output)

    def test_record_read_from_the_portal_with_its_data_service(self):
        service = record("city-api", id="s1", type="data-service", resources=[],
                         endpoint_url=["https://example.org/api"])
        linked = record("linked")
        linked["resources"][0]["access_services"] = [{"uri": "https://data.gov.gr/data-service/city-api"}]
        replies = {'name:"linked"': (200, found_reply([linked])), 'name:"city-api"': (200, found_reply([service]))}
        with FakePortal(replies) as portal, mock.patch.dict(os.environ, {CHECK.BASE_URL_VARIABLE: portal.url}):
            code, output, errors = run(["https://data.gov.gr/dataset/linked"])
            requests = list(portal.requests)
        self.assertEqual((code, errors), (0, ""))
        self.assertIn("| data service of the portal | 2.25 |", output)
        self.assertIn("read from the API of the portal", output)
        self.assertEqual([item["query"]["fq"] for item in requests], ['name:"linked"', 'name:"city-api"'])
        self.assertTrue(all(item["path"] == "/api/3/action/package_search" and item["query"]["rows"] == "1"
                            and item["user_agent"] == CHECK.USER_AGENT for item in requests))

    def test_errors(self):
        with FakePortal({}) as portal, mock.patch.dict(os.environ, {CHECK.BASE_URL_VARIABLE: portal.url}):
            code, _, errors = run(["unknown-record"])
            self.assertEqual(code, 1)
            self.assertIn("has no record with the name 'unknown-record'", errors)
        with FakePortal({'name:"broken"': (500, "error")}) as portal, \
                mock.patch.dict(os.environ, {CHECK.BASE_URL_VARIABLE: portal.url}), \
                mock.patch.object(CHECK, "PAUSE_SECONDS", 0):
            code, _, errors = run(["broken"])
            self.assertEqual(code, 1)
            self.assertIn("no usable answer", errors)
            self.assertIn("--file", errors)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text("not json", encoding="utf-8")
            for arguments, message in ((["--file", str(path)], "cannot be read as JSON records"),
                                       (["--file", str(Path(folder) / "none.json")], "no file at"),
                                       ([], "give a record")):
                code, _, errors = run(arguments)
                self.assertEqual(code, 1, arguments)
                self.assertIn(message, errors)

    def test_no_email_of_a_record_is_printed(self):
        data = record(contact=[{"name": "Office", "email": "person@example.org"}],
                      maintainer_email="person@example.org")
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, data)
            for arguments in (["--file", path], ["--file", path, "--format", "json"]):
                self.assertNotIn("person@example.org", run(arguments)[1])


if __name__ == "__main__":
    unittest.main()
