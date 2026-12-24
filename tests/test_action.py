"""Exercise the isolated action entry point from a separate workspace."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ActionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name) / "checkout"
        self.workspace.mkdir()
        self.output = Path(tmp.name) / "output"

    def invoke(self, name, status, expected):
        self.output.write_text("", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", str(ROOT / "scripts" / "check_action.py")],
            cwd=self.workspace, capture_output=True, text=True,
            env=dict(os.environ, CATALOG_FILE=str(name), GITHUB_WORKSPACE=str(self.workspace),
                     GITHUB_OUTPUT=str(self.output)),
        )
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertEqual(self.output.read_text(encoding="utf-8"), expected)
        logs = result.stdout + result.stderr
        for private in ("Private fixture", "USRC12600001", "03600029145", "::warning::", "Traceback"):
            self.assertNotIn(private, logs)

    def test_examples(self):
        name = "catalog export.csv"
        for file, status, expected in (
            ("catalog-demo-semicolon.csv", 0, "errors=0\nreviews=0\n"),
            ("catalog-demo.csv", 1, "errors=3\nreviews=1\n"),
        ):
            shutil.copy(ROOT / "examples" / file, self.workspace / name)
            self.invoke(name, status, expected)

    def test_review_only_and_private_titles(self):
        path = self.workspace / "input.csv"
        path.write_text("title,isrc,upc\nPrivate fixture,USRC12600001,036000291452\n"
                        "::warning::,USRC12600001,5901234123457\n", encoding="utf-8")
        self.invoke(path.name, 0, "errors=0\nreviews=1\n")
        path.write_text("title,isrc,upc\n::warning:: Private fixture,,\n", encoding="utf-8")
        self.invoke(path.name, 1, "errors=2\nreviews=0\n")

    def test_utf16_export_and_truncated_input(self):
        path = self.workspace / "export.tsv"
        data = ("title\tisrc\tupc\nPrivate fixture\tUSRC12600001\t036000291452\n"
                "::warning::\tUSRC12600001\t5901234123457\n").encode("utf-16")
        path.write_bytes(data)
        self.invoke(path.name, 0, "errors=0\nreviews=1\n")
        path.write_bytes(data[:-1])
        self.invoke(path.name, 2, "")

    def test_input_errors(self):
        path = self.workspace / "Private fixture.csv"
        path.write_bytes(b"\xff")
        for name in (path.name, ".", "../output", "absent.csv", str(self.output)):
            with self.subTest(name=name):
                self.invoke(name, 2, "")
        with path.open("wb") as stream:
            stream.truncate(16 * 1024 * 1024 + 1)
        self.invoke(path.name, 2, "")

    @unittest.skipIf(os.name == "nt", "Creating symlinks may require extra privileges")
    def test_link_outside_workspace(self):
        (self.workspace / "alias.csv").symlink_to(self.output)
        self.invoke("alias.csv", 2, "")
