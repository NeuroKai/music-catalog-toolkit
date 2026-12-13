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
    def test_duplicated_upc_is_flagged(self):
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
        self.assertTrue(any("duplicated UPC" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
