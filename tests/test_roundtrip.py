"""Exercise the exact sample served by the spreadsheet comparison page."""
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from catalog_check import check

PAGE = (Path(__file__).resolve().parents[1] / "docs/roundtrip.html").read_text(encoding="utf-8")
BROWSER = os.environ.get("CATALOG_BROWSER") or shutil.which("google-chrome")


class SpreadsheetTests(unittest.TestCase):
    def test_valid_barcode_can_change_silently(self):
        sample = json.loads(re.search(r'const sample = (".*");', PAGE).group(1))
        self.assertIn("0123456789012", sample)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            for data in (sample, sample.replace("0123456789012", "123456789012")):
                path.write_bytes(data.encode())
                self.assertEqual(check(path), [])

    @unittest.skipUnless(shutil.which("node"), "Requires a JavaScript runtime")
    def test_compare(self):
        logic = PAGE.split("<script>", 1)[1].split("const copy =", 1)[0]
        assertions = r"""
const assert = require('node:assert/strict');
const ok = Array(4).fill("same");
for (const delimiter of [",", ";", "\t"]) {
  const quoted = sample.trim().split("\r\n").map(row =>
    row.split(",").map(cell => '"' + cell + '"').join(delimiter)).join("\n");
  assert.deepEqual(compare("\ufeff" + quoted), ok);
}
assert.deepEqual(compare(sample), ok);
assert.deepEqual(compare(sample.replace(/,0+/g, ",")), Array(4).fill("lost"));
assert.deepEqual(compare(sample.replace("0123456789012","123456789012")), ["same","lost","same","same"]);
for (const value of ["", "7.0", "07x", "<img>", "0007 ", "00007"])
  assert.deepEqual(compare(sample.replace("0007",value)), ["same","same","changed","same"]);
for (const bad of ["", sample + sample, sample.replace("isrc","track"), sample.replace("ZZAAA","QQAAA")])
  assert.equal(compare(bad), null);
"""
        subprocess.run(["node", "-e", logic + assertions], check=True, timeout=10)

    @unittest.skipUnless(BROWSER, "Requires a headless browser")
    def test_download_and_compare(self):
        harness = """
<script>
window.onload = async () => {
  const frame = document.querySelector("iframe");
  const doc = frame.contentDocument;
  const get = id => doc.getElementById(id);
  const sample = decodeURIComponent(get("download").href.split(",")[1]);
  const load = async data => get("file").onchange({target:{files:[new File([data],"sample.csv")]}});
  const result = () => get("summary").textContent;
  get("demo").click();
  if (result() !== "Simulation only" || doc.querySelectorAll("[data-changed]").length !== 4) return;
  await load(sample);
  if (result() !== "All six sample values match.") return;
  await load(sample.replace("0123456789012","123456789012"));
  if (result() !== "Some identifiers changed." || doc.querySelectorAll("[data-changed]").length !== 1) return;
  for (const lang of ["pt","es","en"]) {
    frame.contentWindow.location.hash = lang;
    frame.contentWindow.render();
    if (doc.documentElement.scrollWidth > frame.clientWidth || !doc.documentElement.lang.startsWith(lang)) return;
  }
  await load(new Uint8Array([255]));
  if (doc.querySelectorAll("[data-changed]").length || !result().includes("UTF-8")) return;
  document.body.textContent = "ROUNDTRIP_OK";
};
</script>"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.html"
            path.write_text('<!doctype html><body><iframe width="390" height="1200" srcdoc="'
                            + html.escape(PAGE) + '"></iframe>' + harness, encoding="utf-8")
            result = subprocess.run([BROWSER, "--headless", "--disable-background-networking",
                                     f"--user-data-dir={tmp}/profile", "--virtual-time-budget=4000",
                                     "--dump-dom", path.as_uri()], capture_output=True, text=True, timeout=40)
            self.assertEqual(result.returncode, 0, result.stderr[-600:])
            self.assertIn("<body>ROUNDTRIP_OK</body>", result.stdout[-500:])
