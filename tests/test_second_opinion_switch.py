"""The switch of the second opinion in web/features.json: what the pages, a result drawn in the browser and the
local preview show and answer in each of its two positions.

Usage:
    python -m unittest discover -s tests
"""

import json
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from html import escape
from pathlib import Path

from aiready import jev
from aiready.texts import load_texts
from fake_model import model_stub
from fake_portal import FakePortal, found_reply
from sample_pages import EXAMPLE, SOURCE, snapshot_record
from web import browser, build, features, pages, preview

# What a visitor could see or follow of the second opinion: its name in both languages, the model and its company,
# the page and the tab of the second opinion, the addresses of its two relays and the marks of its parts on a page.
SECOND_OPINION_MARKS = re.compile(
    r"δε[υύ]τερ\w* γν[ωώ]μ|δε[υύ]τερ\w* αν[αά]γνωσ|second opinion|second reading|\bjev\b|typesafe|second-opinion|"
    r"/api/reading|/api/fields|recent-badge|opinion-prompt|opinion-link|criterion-opinion",
    re.IGNORECASE,
)
VERSIONS = {"assets": "assets", "checks": "checks", "excel": "excel"}
PAGES_WITHOUT_OPINION = {"404.html", "index.html", "guide/index.html", "criteria/index.html", "terms/index.html",
                         "en/index.html", "en/guide/index.html", "en/criteria/index.html", "en/terms/index.html"}
CLOSED_TEXTS = ("terms.updated_without_opinion", "terms.data.text_without_opinion", "terms.storage.text_without_opinion")
TABLE = "0c5a6f2e-1b7d-4c1e-9a43-2f6b8d0e9a11"
KEY = "ts-trial-key-0123456789"


def written_pages(folder: Path, second_opinion: bool) -> dict[str, str]:
    """Every page of the site, by its place in the site, as the build writes it for one position of the switch."""
    build.write_pages(folder, "https://data.gov.gr", False, VERSIONS, second_opinion=second_opinion)
    return {path.relative_to(folder).as_posix(): path.read_text(encoding="utf-8") for path in sorted(folder.rglob("*.html"))}


def part(page: str, opening: str, closing: str) -> str:
    """Part of a page from an opening text to the first closing text after it."""
    start = page.index(opening)
    return page[start:page.index(closing, start) + len(closing)]


def menu_links(page: str) -> int:
    return part(page, '<nav class="site-nav"', "</nav>").count("<a ")


def result_tabs(page: str) -> list[str]:
    return re.findall(r'role="tab" id="tab-([a-z-]+)"', part(page, '<template id="example-result">', "</template>"))


def criteria_with_a_note(page: str) -> set[str]:
    """Criteria whose card on the page of the criteria carries the note on the second opinion."""
    return {card[1] for card in re.finditer(r'<section class="criterion" id="([A-Z0-9]+)".*?</section>', page, re.S)
            if "criterion-opinion" in card[0]}


def answer_of(address: str, sent: dict | None = None):
    """Status, headers and body of the answer to a GET request, or to a POST request when something is sent."""
    data = None if sent is None else json.dumps(sent).encode("utf-8")
    request = urllib.request.Request(address, data=data, headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(request, timeout=10) as reply:
            return reply.status, reply.headers, reply.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        with error:
            return error.code, error.headers, error.read().decode("utf-8")


class SwitchFileTest(unittest.TestCase):
    def test_file_of_the_repository_holds_the_switch_as_true_or_false(self):
        switches = features.load_features()
        self.assertEqual(list(switches), ["second_opinion"])
        self.assertIsInstance(switches["second_opinion"], bool)

    def test_switch_that_is_missing_unknown_or_not_true_or_false_stops_the_build(self):
        contents = ('{"second_opinon": false}', '{"second_opinion": "false"}', '{"second_opinion": 0}',
                    '{"second_opinion": null}', '{"second_opinion": false, "other": true}', "{}", "[]",
                    "second_opinion = false")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "features.json"
            for content in contents:
                path.write_text(content, encoding="utf-8")
                with self.subTest(content=content), self.assertRaises(ValueError):
                    features.load_features(path)

    def test_both_positions_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "features.json"
            for position in (True, False):
                path.write_text(json.dumps({"second_opinion": position}), encoding="utf-8")
                self.assertEqual(features.load_features(path), {"second_opinion": position})


class ClosedSwitchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = written_pages(Path(cls.enterClassContext(tempfile.TemporaryDirectory())), second_opinion=False)

    def test_no_page_names_the_second_opinion_the_model_or_its_key(self):
        for path, page in self.pages.items():
            with self.subTest(path=path):
                self.assertEqual(SECOND_OPINION_MARKS.findall(page), [])

    def test_page_of_the_second_opinion_is_not_written(self):
        self.assertEqual(set(self.pages), PAGES_WITHOUT_OPINION)

    def test_menu_holds_the_other_four_pages(self):
        for path, page in self.pages.items():
            self.assertEqual(menu_links(page), 4, path)

    def test_result_has_the_tabs_of_the_checks_and_of_the_checklist(self):
        for path in ("index.html", "en/index.html"):
            result = part(self.pages[path], '<template id="example-result">', "</template>")
            self.assertEqual(result_tabs(self.pages[path]), ["checks", "checklist"])
            self.assertEqual(re.findall(r'role="tabpanel" id="panel-([a-z-]+)"', result), ["checks", "checklist"])
            self.assertEqual(re.findall(r'<nav class="panel-next".*?</nav>', result, re.S)[0].count("<a "), 1)

    def test_terms_leave_out_the_second_opinion_and_name_their_own_version(self):
        for path, language in (("terms/index.html", "el"), ("en/terms/index.html", "en")):
            texts, page = load_texts(language), self.pages[path]
            self.assertEqual(re.findall(r'<h2 id="([a-z]+)">', page),
                             [section for section in pages.TERMS_SECTIONS if section != "reading"])
            for key in CLOSED_TEXTS:
                self.assertIn(escape(texts.text(key)), page, key)
            self.assertIn("4", texts.text("terms.updated_without_opinion"))

    def test_home_page_gives_the_script_no_address_of_a_relay_of_the_second_opinion(self):
        for path in ("index.html", "en/index.html"):
            body = part(self.pages[path], "<body", ">")
            self.assertIn('data-proxy="/api/record"', body)
            self.assertNotIn("data-reading", body)
            self.assertNotIn("data-fields", body)


class OpenSwitchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = written_pages(Path(cls.enterClassContext(tempfile.TemporaryDirectory())), second_opinion=True)

    def test_page_of_the_second_opinion_is_written_in_both_languages(self):
        self.assertEqual(set(self.pages), PAGES_WITHOUT_OPINION | {"second-opinion/index.html", "en/second-opinion/index.html"})

    def test_every_part_of_the_second_opinion_is_on_the_pages(self):
        for prefix, language in (("", "el"), ("en/", "en")):
            texts, home = load_texts(language), self.pages[f"{prefix}index.html"]
            self.assertEqual(menu_links(home), 5)
            self.assertIn('data-reading="/api/reading"', home)
            self.assertIn('data-fields="/api/fields"', home)
            self.assertIn('<p class="opinion-prompt">', home)
            self.assertIn('class="recent-badge"', part(home, '<template id="recent-item">', "</template>"))
            self.assertEqual(result_tabs(home), ["checks", "second-opinion", "checklist"])
            self.assertIn(f'<h2>{escape(texts.text("guide.reading.title"))}</h2>', self.pages[f"{prefix}guide/index.html"])
            terms = self.pages[f"{prefix}terms/index.html"]
            self.assertIn('<h2 id="reading">', terms)
            for key in ("terms.updated", "terms.data.text", "terms.storage.text"):
                self.assertIn(escape(texts.text(key)), terms, key)

    def test_criteria_that_the_model_is_asked_about_carry_the_note_on_the_second_opinion(self):
        asked = {statement.criterion for statement in jev.STATEMENTS} | {jev.CATEGORY_QUESTION.criterion}
        self.assertEqual(asked, {"M1", "M2", "M8", "M9", "AI2", "AI7"})
        for path in ("criteria/index.html", "en/criteria/index.html"):
            self.assertEqual(criteria_with_a_note(self.pages[path]), asked, path)


class BrowserResultTest(unittest.TestCase):
    def test_result_drawn_in_the_browser_follows_the_position_that_the_page_passes(self):
        reply, day = found_reply([snapshot_record(EXAMPLE)]), SOURCE.date.isoformat()
        closed = json.loads(browser.assess_reply(reply, EXAMPLE, "el", day, False))["html"]
        opened = json.loads(browser.assess_reply(reply, EXAMPLE, "el", day, True))["html"]
        self.assertEqual(SECOND_OPINION_MARKS.findall(closed), [])
        self.assertIn('id="tab-second-opinion"', opened)
        self.assertEqual(json.loads(browser.assess_reply(reply, EXAMPLE, "el", day))["html"], opened)

    def test_example_drawn_in_the_browser_follows_the_position_too(self):
        record = build.EXAMPLE_RECORD.read_text(encoding="utf-8")
        closed = json.loads(browser.assess_example(record, "en", build.EXAMPLE_DATE, False))["html"]
        self.assertEqual(SECOND_OPINION_MARKS.findall(closed), [])
        self.assertIn('id="tab-second-opinion"', json.loads(browser.assess_example(record, "en", build.EXAMPLE_DATE))["html"])


class ClosedPreviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        (site / "404.html").write_text("<p>no such page</p>", encoding="utf-8")
        reply = found_reply([{"name": "troxaia-atyxhmata", "type": "dataset"}])
        cls.portal = cls.enterClassContext(FakePortal({'name:"troxaia-atyxhmata"': (200, reply)}))
        cls.model, model_address = cls.enterClassContext(model_stub())
        cls.server = preview.preview_server(site, port=0, portal=cls.portal.url, model=model_address, second_opinion=False)
        cls.addClassCleanup(cls.server.server_close)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)
        cls.address = f"http://127.0.0.1:{cls.server.server_port}"

    def test_relays_of_the_second_opinion_answer_not_found_and_call_nobody(self):
        asked_model, asked_portal = len(self.model.received), len(self.portal.requests)
        sent = {"key": KEY, "request": jev.request_body(jev.publisher_texts({"title": "Στάσεις", "notes": "Οι στάσεις."}))}
        for address, body in (("/api/reading", sent), ("/api/reading", None), (f"/api/fields?resource={TABLE}", None),
                              (f"/api/fields?resource={TABLE}", sent)):
            with self.subTest(address=address, method="POST" if body else "GET"):
                status, _, answer = answer_of(self.address + address, body)
                self.assertEqual((status, answer), (404, ""))
        self.assertEqual(len(self.model.received), asked_model)
        self.assertEqual(len(self.portal.requests), asked_portal)

    def test_relay_of_the_catalogue_answers_as_before(self):
        status, _, body = answer_of(self.address + "/api/record?name=troxaia-atyxhmata")
        self.assertEqual(status, 200)
        self.assertIn("troxaia-atyxhmata", body)


if __name__ == "__main__":
    unittest.main()
