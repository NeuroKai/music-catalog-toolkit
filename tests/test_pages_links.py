"""Check the project site's Markdown links without making network requests."""

import re
import unittest
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://neurokai.github.io/music-catalog-toolkit/"
RAW = "https://raw.githubusercontent.com/NeuroKai/music-catalog-toolkit/main/"
BLOB = "https://github.com/NeuroKai/music-catalog-toolkit/blob/main/"


class PagesLinkTests(unittest.TestCase):
    def test_guide_links(self):
        for guide in (ROOT / "docs").glob("*.md"):
            page = SITE + guide.with_suffix(".html").name
            for link in re.findall(r"\]\(([^)\s]+)\)", guide.read_text(encoding="utf-8")):
                with self.subTest(guide=guide.name, link=link):
                    if not urlsplit(link).scheme:
                        self.assertTrue(urljoin(page, link).startswith(SITE))
                    for prefix in (RAW, BLOB):
                        if link.startswith(prefix):
                            path = urlsplit(link[len(prefix):]).path
                            self.assertTrue((ROOT / path).is_file())

    def test_localized_install_commands(self):
        guide = (ROOT / "docs/independent-verification.md").read_text(encoding="utf-8")
        quickstart = (ROOT / "docs/quickstart.md").read_text(encoding="utf-8")
        sections = dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", guide, re.M | re.S))

        def commands(heading):
            return re.findall(r"```(?:sh|powershell)\n(.*?)```", sections[heading], re.S)

        original = commands("Install without activation")
        self.assertEqual(len(original), 2)
        for heading in ("Instalar sem ativar o ambiente virtual", "Instalar sin activar el entorno virtual"):
            with self.subTest(heading=heading):
                self.assertEqual(commands(heading), original)
                fragment = "#" + heading.lower().replace(" ", "-")
                self.assertIn("independent-verification.md" + fragment, quickstart)
                self.assertIn("](" + fragment + ")", guide)

    def test_localized_guide_titles(self):
        guide = (ROOT / "docs/independent-verification.md").read_text(encoding="utf-8")
        for title in (
            "Verify the published catalog checker | music-catalog-toolkit",
            "Verificar o validador publicado | music-catalog-toolkit",
            "Verificar el validador publicado | music-catalog-toolkit",
        ):
            with self.subTest(title=title):
                self.assertIn(title, guide)
        self.assertIn('fragment.startsWith("instalar-sem-")', guide)
        self.assertIn('fragment.startsWith("instalar-sin-")', guide)
        self.assertIn('document.querySelector("h1")', guide)
        self.assertIn('const headings = {', guide)
