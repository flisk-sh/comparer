"""Flisk Sans is the one text typeface, and every page kind links its stylesheet.

Static checks read the layout and stylesheet. With SITE_DIR=_site set (CI, after the build) every
built HTML page (home, tabs, pick, about, 404) is checked too. GitHub Pages cannot set headers and
this site has no CSP meta tag, so there is no CSP to update.
"""
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = '<link rel="stylesheet" href="https://flisk.si/assets/fonts/flisk-sans.css?v=1">'
OLD_HOSTS = ("fontshare.com",)


def head_of(html):
    return html[html.index("<head"):html.index("</head>")]


class Typeface(unittest.TestCase):
    def test_layout_links_flisk_sans_once_before_the_site_stylesheet(self):
        html = (ROOT / "_layouts" / "default.html").read_text()
        self.assertEqual(html.count(LINK), 1)
        self.assertLess(html.index(LINK), html.index("/assets/css/style.css"))

    def test_old_font_is_gone(self):
        for path in [ROOT / "_layouts" / "default.html", ROOT / "assets" / "css" / "style.css"]:
            text = path.read_text()
            for host in OLD_HOSTS:
                self.assertNotIn(host, text)
            self.assertNotIn("Satoshi", text)

    def test_css_uses_flisk_sans_first_with_headline_type(self):
        css = (ROOT / "assets" / "css" / "style.css").read_text()
        self.assertIn('--font-body: "Flisk Sans", system-ui', css)
        self.assertIn("font-weight: 450;\n  line-height: 1.15;\n  letter-spacing: -0.016em;", css)

    def test_footer_says_github_gets_the_ip(self):
        self.assertIn("raw.githubusercontent.com", (ROOT / "_layouts" / "default.html").read_text())

    @unittest.skipUnless(os.environ.get("SITE_DIR"), "set SITE_DIR to the built site")
    def test_every_built_page_links_flisk_sans(self):
        pages = [p for p in Path(os.environ["SITE_DIR"]).rglob("*.html") if "<head" in p.read_text()]
        self.assertTrue(pages)
        for page in pages:
            with self.subTest(page=str(page)):
                self.assertEqual(head_of(page.read_text()).count(LINK), 1)


if __name__ == "__main__":
    unittest.main()
