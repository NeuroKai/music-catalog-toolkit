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
