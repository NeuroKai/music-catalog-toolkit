import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from catalog_check import check
from isrc import is_valid_isrc, normalize_isrc
from royalty import split_revenue
from upc import is_valid_ean13, is_valid_upc


class TestIdentifiers(unittest.TestCase):
    def test_isrc(self):
        self.assertTrue(is_valid_isrc("BR-XXX-26-00001"))
        self.assertFalse(is_valid_isrc("BR-XXX-26-0001"))
        self.assertEqual(normalize_isrc("br-xxx-26-00001"), "BRXXX2600001")

    def test_upc_and_ean13(self):
        self.assertTrue(is_valid_upc("036000291452"))
        self.assertFalse(is_valid_upc("036000291453"))
        self.assertTrue(is_valid_ean13("5901234123457"))


class TestRoyaltySplit(unittest.TestCase):
    def test_exact_cents(self):
        result = split_revenue(999, [("A", 33.33), ("B", 33.33), ("C", 33.34)])
        self.assertEqual(sum(v for _, v in result), 999)

    def test_rejects_bad_percentages(self):
        with self.assertRaises(ValueError):
            split_revenue(10000, [("A", 60), ("B", 30)])


class TestCatalogCheck(unittest.TestCase):
    def test_repeated_upc_without_release_column_is_review(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["title", "isrc", "upc"])
            writer.writerow(["Song One", "BRXXX2600001", "036000291452"])
            writer.writerow(["Song Two", "BRXXX2600002", "036000291452"])
            path = f.name
        try:
            problems = check(path)
        finally:
            os.unlink(path)
        self.assertTrue(any(s == "review" and "036000291452" in m
                            for s, m in problems))



class TestCatalogContext(unittest.TestCase):
    def _check(self, text):
        import tempfile, os, sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from catalog_check import check
        with tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8"
        ) as f:
            f.write(text)
            path = f.name
        try:
            return check(path)
        finally:
            os.unlink(path)

    def test_tracks_sharing_release_upc_are_not_flagged(self):
        findings = self._check(
            "title,release,isrc,upc\n"
            "A,Album,USRC12600001,036000291452\n"
            "B,Album,USRC12600002,036000291452\n"
        )
        self.assertEqual(findings, [])

    def test_upc_across_releases_is_error(self):
        findings = self._check(
            "title,release,isrc,upc\n"
            "A,Album One,USRC12600001,036000291452\n"
            "B,Album Two,USRC12600002,036000291452\n"
        )
        self.assertTrue(any(s == "error" and "different releases" in m
                            for s, m in findings))

    def test_equivalent_upc_and_ean_conflict(self):
        header = "title,release_id,isrc,upc\n"
        first = "A,demo-01,ZZAAA2600001,036000291452\n"
        second = "B,demo-02,ZZAAA2600002,0036000291452\n"
        expected = [("error", "UPC 0036000291452 / 036000291452 "
                              "shared by different releases: demo-01, demo-02")]
        for rows in (first + second, second + first):
            self.assertEqual(self._check(header + rows), expected)
        self.assertEqual(self._check(header + first + second.replace("demo-02", "demo-01")), [])
        reviews = self._check(header + first + second.replace("demo-02", ""))
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0][0], "review")
        self.assertIn("0036000291452 / 036000291452", reviews[0][1])
        self.assertEqual(self._check(header + first + second.replace(
            "0036000291452", "0036000291453")), [("error", "B: invalid UPC 0036000291453")])

    def test_repeated_isrc_is_review_not_error(self):
        findings = self._check(
            "title,release,isrc,upc\n"
            "A,Album,USRC12600001,036000291452\n"
            "A (Live),Live Album,USRC12600001,5901234123457\n"
        )
        self.assertEqual([s for s, _ in findings], ["review"])

    def test_semicolon_delimiter_and_aliases(self):
        findings = self._check(
            "track;album;isrc;barcode\n"
            "A;Album;USRC12600001;036000291452\n"
        )
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
