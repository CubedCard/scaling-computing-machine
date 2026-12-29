import json
import os
import unittest
from unittest.mock import patch

from app import create_app
from routes.jokes import JOKES


BROWSER = {"User-Agent": "Browser", "Accept": "text/html"}
CURL = {"User-Agent": "curl/8.0", "Accept": "*/*"}
PROFILE = {
    "name": "Example <Owner>",
    "site_url": "https://portfolio.example/",
    "bio": {
        "headline": "Systems developer",
        "paragraphs": ["Tools for curious people."],
        "interests": ["Databases"],
    },
    "projects": [
        {
            "name": "Sample project",
            "url": "https://example.com/project",
            "description": "A useful project.",
        }
    ],
    "contacts": [{"label": "Email", "url": "mailto:hello@example.com"}],
}


class PagesTest(unittest.TestCase):
    def setUp(self):
        with patch.dict(os.environ, PROFILE_JSON=json.dumps(PROFILE)):
            self.client = create_app().test_client()

    def test_browser_and_terminal_render_the_same_profile(self):
        pages = {
            "/": ["curl https://portfolio.example/"],
            "/projects": ["Sample project", "https://example.com/project", "A useful project."],
            "/whoami": ["Systems developer", "Tools for curious people.", "Databases"],
            "/contact": ["Email", "mailto:hello@example.com"],
        }
        for path, values in pages.items():
            with self.subTest(path=path):
                html = self.client.get(path, headers=BROWSER)
                terminal = self.client.get(path, headers=CURL)
                self.assertEqual(html.status_code, 200)
                self.assertEqual(terminal.status_code, 200)
                self.assertEqual(html.mimetype, "text/html")
                self.assertEqual(terminal.mimetype, "text/plain")
                self.assertEqual(set(html.vary), {"Accept", "User-Agent"})
                for value in values:
                    self.assertIn(value, html.text)
                    if path != "/":
                        self.assertIn(value, terminal.text)
        home = self.client.get("/", headers=BROWSER).text
        self.assertIn("Example &lt;Owner&gt;", home)
        self.assertNotIn("Example <Owner>", home)
        self.assertIn(
            "curl https://portfolio.example/projects",
            self.client.get("/", headers=CURL).text,
        )

    def test_unknown_url_still_falls_back_by_client(self):
        browser = self.client.get("/missing/path", headers=BROWSER)
        terminal = self.client.get("/missing/path", headers=CURL)
        self.assertEqual((browser.status_code, browser.location), (302, "/"))
        self.assertEqual(terminal.mimetype, "text/plain")
        self.assertIn("Example <Owner>", terminal.text)

    def test_direct_browser_route_selects_exactly_one_panel_and_link(self):
        html = self.client.get("/whoami", headers=BROWSER).text
        self.assertIn("<title>Whoami</title>", html)
        self.assertIn('data-page="whoami" aria-current="page"', html)
        self.assertEqual(html.count('aria-current="page"'), 1)
        self.assertIn('<section id="page-whoami">', html)
        for other in ("index", "projects", "contact"):
            self.assertIn(f'<section id="page-{other}" hidden>', html)

    def test_home_joke_setup_and_punchline_are_from_the_same_entry(self):
        setup, punchline = JOKES[-1]
        with patch("routes.pages.choice", return_value=(setup, punchline)):
            html = self.client.get("/", headers=BROWSER).text
            terminal = self.client.get("/", headers=CURL).text
        self.assertIn(f'id="joke-setup">{setup}</strong>', html)
        self.assertIn(f'id="joke-punchline">{punchline}</p>', html)
        lines = terminal.splitlines()
        answer = lines.index(punchline)
        self.assertIn(setup, lines[answer - 1])
