import json
import os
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

    def test_optimized_install_check_rejects_wrong_cli(self):
        # Simulate a tool that reports a clean catalog even for known errors.
        probe = """
import subprocess
from unittest.mock import patch
from scripts import smoke_installed

with patch.object(smoke_installed, "run", return_value=subprocess.CompletedProcess(
        ["synthetic"], 0, stdout="[]", stderr="")):
    smoke_installed.main()
"""
        result = subprocess.run(
            [sys.executable, "-O", "-c", probe, "synthetic"], cwd=ROOT,
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("known findings", result.stderr)
        self.assertNotIn("passed", result.stdout)

    def test_tab_export_byte_orders(self):
        data = ('title\tisrc\tupc\r\n"Canção 月\tMix"\tUSRC12600001\t036000291452\r\n'
                'Outro\tUSRC12600001\t5901234123457\r\n')
        expected = self.catalog(data)
        self.assertEqual([level for level, _ in expected], ["review"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "export.tsv"
            for encoding in ("utf-8", "utf-16-le", "utf-16-be"):
                with self.subTest(encoding=encoding):
                    for markers in ("\ufeff", "\ufeff\ufeff"):
                        for directive in ("", '"sep=\t"\r\n'):
                            path.write_bytes((markers + directive + data).encode(encoding))
                            self.assertEqual(check(path), expected)

    def test_invalid_catalog_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "export.csv"
            for data in (b"\xff", b"\xff\xfeA", b"\xfe\xffA", b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff"):
                with self.subTest(data=data), self.assertRaises(UnicodeError):
                    path.write_bytes(data)
                    check(path)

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

    def test_redirected_reports_preserve_unicode(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp) / "catalog.csv"
            catalog.write_text(
                "title,release_id,isrc,upc\n"
                "Canção 月,single,ZZAAA2600001,036000291452\n"
                "Canção 月,album,ZZAAA2600001,5901234123457\n",
                encoding="utf-8",
            )
            for fmt in ("json", "csv", "text"):
                with self.subTest(fmt=fmt):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "catalog_check.py"), str(catalog), "--format", fmt],
                        env=dict(os.environ, PYTHONIOENCODING="cp1252"), capture_output=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    report = result.stdout.decode("utf-8")
                    self.assertIn("Canção 月", report)
                    self.assertIn("review", report)
                    if fmt == "csv":
                        self.assertEqual(len(report.splitlines()), 2)

    def test_stdin_matches_file(self):
        command = [sys.executable, str(ROOT / "catalog_check.py"), "--format", "json"]
        for name in ("catalog-demo-semicolon.csv", "single-album.csv", "catalog-demo.csv"):
            path = ROOT / "examples" / name
            expected = subprocess.run(command + [str(path)], capture_output=True)
            for encoding in ("utf-8", "utf-16"):
                with self.subTest(name=name, encoding=encoding):
                    data = path.read_text(encoding="utf-8").encode(encoding)
                    result = subprocess.run(command + ["--stdin"], input=data, capture_output=True)
                    self.assertEqual(result.returncode, expected.returncode, result.stderr)
                    self.assertEqual(result.stdout, expected.stdout)
                    self.assertEqual(result.stderr, b"")

    def test_stdin_input_errors(self):
        command = [sys.executable, str(ROOT / "catalog_check.py"), "--stdin"]
        for data, reason in ((b"\xff", b"Unable to read"), (b"x" * (16 * 1024 * 1024 + 1), b"16 MiB")):
            result = subprocess.run(command, input=data, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertIn(reason, result.stderr)
        both = subprocess.run(command + ["catalog.csv"], input=b"", capture_output=True)
        self.assertEqual(both.returncode, 2)
        self.assertIn(b"usage:", both.stderr)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "catalog.csv"
            p.write_text("title,isrc,upc\nSong,,\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "catalog_check.py"), str(p), "--format", "json"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(all(x["severity"] == "error" for x in json.loads(r.stdout)))
