"""Exercise the exact sample served by the spreadsheet comparison page."""
import errno
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from urllib.parse import unquote

from catalog_check import check

PAGE = (Path(__file__).resolve().parents[1] / "docs/roundtrip.html").read_text(encoding="utf-8")
BROWSER = os.environ.get("CATALOG_BROWSER") or shutil.which("google-chrome")


class SpreadsheetTests(unittest.TestCase):
    def test_valid_barcode_can_change_silently(self):
        sample = json.loads(re.search(r'const sample = (".*");', PAGE).group(1))
        self.assertIn("0123456789012", sample)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            for data in (sample, sample.replace("0123456789012", "123456789012"),
                         sample.replace("São", "SÃ£o")):
                path.write_bytes(data.encode())
                self.assertEqual(check(path), [])

    @unittest.skipUnless(shutil.which("node"), "Requires a JavaScript runtime")
    def test_compare(self):
        logic = PAGE.split("<script>", 1)[1].split("const copy =", 1)[0]
        assertions = r"""
const assert = require('node:assert/strict');
const ok = Array(6).fill("same");
for (const delimiter of [",", ";", "\t"]) {
  const quoted = sample.trim().split("\r\n").map(row =>
    row.split(",").map(cell => '"' + cell + '"').join(delimiter)).join("\n");
  assert.deepEqual(compare("\ufeff\ufeff" + quoted), ok);
}
assert.deepEqual(compare(sample), ok);
assert.deepEqual(readCopy(Buffer.from(sample)), {values: ok, utf16: false});
const tsv = sample.replace(/,/g, "\t");
const marked = text => Buffer.from("\ufeff" + text, "utf16le");
for (const encode of [marked, text => marked(text).swap16()]) {
  assert.deepEqual(readCopy(encode(tsv)), {values: ok, utf16: true});
  const lost = tsv.replace("0123456789012", "123456789012");
  assert.deepEqual(readCopy(encode(lost)).values, ["same", "lost", "same", "same", "same", "same"]);
  assert.throws(() => readCopy(encode(tsv).subarray(0, -1)), TypeError);
}
assert.throws(() => readCopy(Buffer.from(tsv, "utf16le")), TypeError);
assert.throws(() => readCopy(Uint8Array.of(255)), TypeError);
const utf32le = Buffer.from([0xff, 0xfe, 0, 0, 0x74, 0, 0, 0]);
assert.throws(() => readCopy(utf32le), TypeError);
assert.throws(() => readCopy(Buffer.from(utf32le).swap32()), TypeError);

assert.deepEqual(compare(sample.replace(/,0+/g, ",")), ["lost","lost","lost","lost","same","same"]);
assert.deepEqual(compare(sample.replace("0123456789012","123456789012")), ["same","lost","same","same","same","same"]);
assert.deepEqual(compare(sample.replace("São","SÃ£o")), ["same","same","same","same","changed","same"]);
assert.deepEqual(compare(sample.replace("Тихий маяк","????? ????")), ["same","same","same","same","same","changed"]);
const previous = sample.split("\r\n").map(row => row.split(",").slice(0, 3).join(",")).join("\r\n");
assert.deepEqual(compare(previous), Array(4).fill("same"));
for (const value of ["", "7.0", "07x", "<img>", "0007 ", "00007"])
  assert.deepEqual(compare(sample.replace("0007",value)), ["same","same","changed","same","same","same"]);
for (const bad of ["", sample + sample, sample.replace("isrc","track"), sample.replace("ZZAAA","QQAAA")])
  assert.equal(compare(bad), null);
"""
        subprocess.run(["node", "-e", logic + assertions], check=True, timeout=10)

    @unittest.skipUnless(BROWSER, "Requires a headless browser")
    def test_download_and_compare(self):
        harness = """
<script>
async function verify() {
  const expect = (ok, label) => { if (!ok) throw Error(label); };
  const frame = document.querySelector("iframe");
  const doc = frame.contentDocument;
  const get = id => doc.getElementById(id);
  const sample = decodeURIComponent(get("download").href.split(",")[1]);
  const load = async data => get("file").onchange({target:{files:[new File([data],"sample.csv")]}});
  const result = () => get("summary").textContent;
  get("demo").click();
  const changes = () => doc.querySelectorAll("[data-changed]").length;
  expect(result() === "Simulation only" && changes() === 4, "simulation");
  await load(sample);
  expect(result() === "The titles and identifiers match.", "original CSV");
  await load(sample.replace("0123456789012","123456789012"));
  expect(result() === "Some sample values changed." && changes() === 1, "missing zero");
  await load(sample.replace("São","SÃ£o"));
  expect(result().includes("import the original as UTF-8") && changes() === 1, "misdecoded title");
  expect(doc.querySelector("[data-changed]").parentElement.children[0].textContent === "2 / title", "title marker");
  const previous = sample.split("\\r\\n").map(row => row.split(",").slice(0, 3).join(",")).join("\\r\\n");
  await load(previous);
  expect(result() === "The identifiers match. Download the current sample to check titles." &&
    changes() === 0 && get("rows").rows.length === 4, "previous sample");
  const utf16 = sample.split("").flatMap(c => {
    const code = c.charCodeAt(0);
    return [code & 255, code >> 8];
  });
  const unicode = new Uint8Array([255, 254, ...utf16]);
  await load(unicode);
  expect(result().includes("The titles and identifiers match."), "UTF-16 sample");
  for (const [lang, title] of [
    ["pt", "Sua planilha apagou um zero?"],
    ["es", "¿Tu hoja de cálculo borró un cero?"],
    ["en", "Does your spreadsheet keep leading zeros?"],
  ]) {
    frame.contentWindow.location.hash = lang;
    frame.contentWindow.render();
    expect(doc.title === title + " | Music Catalog Toolkit", "spreadsheet tab title " + lang);
    expect(doc.documentElement.scrollWidth <= frame.clientWidth, "overflow " + lang);
    expect(doc.documentElement.lang.startsWith(lang), "language " + lang);
    expect(result().includes("UTF-16") && result().includes("UTF-8"), "encoding hint " + lang);
  }
  await load(sample);
  expect(!result().includes("UTF-16"), "stale encoding hint");
  await load(new Uint8Array([255]));
  expect(changes() === 0 && result().includes("UTF-8"), "invalid encoding");
}
window.onload = async () => {
  let status = "ROUNDTRIP_OK";
  try { await verify(); } catch (error) { status = String(error); }
  await fetch("/result/" + encodeURIComponent(status));
};
</script>"""
        # A DOM dump on a virtual clock can precede completion of real File reads.
        # Serve only this fixture on loopback and wait for the final assertion.
        page = ('<!doctype html><meta charset="utf-8"><body><iframe width="390" height="1200" srcdoc="'
                + html.escape(PAGE) + '"></iframe>' + harness).encode()
        results = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path.startswith("/result/"):
                    self.send_response(204)
                    self.end_headers()
                    results.append(unquote(self.path[len("/result/"):]))
                    return
                if self.path != "/":
                    return self.send_error(404)
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(page)

        # A browser helper may still be flushing the profile after the parent exits.
        # Retry only directory cleanup, never the browser or its assertions.
        def cleanup(profile):
            deadline = time.monotonic() + 2
            while True:
                try:
                    profile.cleanup()
                    return
                except OSError as exc:
                    if exc.errno != errno.ENOTEMPTY or time.monotonic() >= deadline:
                        raise
                    time.sleep(0.1)

        profile = tempfile.TemporaryDirectory()
        self.addCleanup(cleanup, profile)
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            server.timeout = 0.2
            args = [BROWSER, "--headless", "--disable-background-networking",
                    f"--user-data-dir={profile.name}/profile", f"http://127.0.0.1:{server.server_port}/"]
            with subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as browser:
                try:
                    deadline = time.monotonic() + 30
                    while not results and browser.poll() is None and time.monotonic() < deadline:
                        server.handle_request()
                    self.assertTrue(results, f"No result from browser (exit {browser.poll()})")
                    self.assertEqual(results, ["ROUNDTRIP_OK"])
                finally:
                    browser.terminate()
                    try:
                        browser.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        browser.kill()
