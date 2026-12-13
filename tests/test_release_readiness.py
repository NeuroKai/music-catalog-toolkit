import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from catalog_check import check
from royalty import split_revenue

ROOT = Path(__file__).resolve().parents[1]

class ReleaseReadinessTests(unittest.TestCase):
    def catalog(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "catalog.csv"
            p.write_text(text, encoding="utf-8")
            return check(p)

    def test_empty_and_missing_columns(self):
        for text in ("", "title,isrc,upc\n", "title\nSong\n"):
            self.assertTrue(any(s == "error" for s, _ in self.catalog(text)))

    def test_release_id_disambiguates_titles(self):
        data = "title,release,release_id,isrc,upc\nA,Album,1,USRC12600001,036000291452\nB,Album,2,USRC12600002,036000291452\n"
        self.assertTrue(any(s == "error" for s, _ in self.catalog(data)))

    def test_incomplete_release_identity(self):
        data = "title,release_id,isrc,upc\nA,1,USRC12600001,036000291452\nB,,USRC12600002,036000291452\n"
        self.assertTrue(any(s == "review" for s, _ in self.catalog(data)))

    def test_royalty_exact_and_invalid(self):
        total = 10**40 + 1
        payouts = split_revenue(total, [("A", 33.33), ("B", 66.67)])
        self.assertEqual(sum(v for _, v in payouts), total)
        for splits in ([("A", -1), ("B", 101)], [("A", 99.999)], [("A", float("nan"))], [("A", 50), ("A", 50)]):
            with self.assertRaises(ValueError):
                split_revenue(100, splits)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "catalog.csv"
            p.write_text("title,isrc,upc\nSong,,\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "catalog_check.py"), str(p), "--format", "json"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(all(x["severity"] == "error" for x in json.loads(r.stdout)))
