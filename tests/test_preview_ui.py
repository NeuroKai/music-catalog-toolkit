"""Optional end-to-end smoke test with a local headless browser."""

import html
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BROWSER = os.environ.get("CATALOG_BROWSER") or shutil.which("google-chrome")

# Use an iframe so the test width is independent of minimum browser window size.
HARNESS = r"""
<script>
async function verify() {
  const frame = document.querySelector('iframe');
  const doc = frame.contentDocument;
  const get = id => doc.getElementById(id);
  const expect = (check, message) => { if (!check) throw Error(message); };
  const summary = () => get('summary').textContent;
  try {
    expect(doc.documentElement.scrollWidth <= frame.clientWidth, 'Horizontal overflow');
    expect(summary() === '3 errors · 1 review', 'Initial demo');
    get('clean').click();
    expect(summary() === '0 errors · 0 reviews', 'Clean demo');
    get('csv').value = get('csv').value.replace('demo-01', 'demo-02');
    get('csv').dispatchEvent(new Event('input'));
    expect(get('save').disabled, 'Stale report');
    get('validate').click();
    expect(summary() === '1 error · 0 reviews', 'Release conflict');
    get('clear').click();
    expect(!get('csv').value && get('save').disabled, 'Clear');
    const file = new File(['isrc,upc\n' + ',\n'.repeat(80)], 'synthetic.csv');
    await get('file').onchange({target: {files: [file]}});
    expect(get('out').children.length === 100, 'Visible findings limit');
    let blob;
    frame.contentWindow.URL.createObjectURL = data => { blob = data; return 'about:blank'; };
    frame.contentWindow.HTMLAnchorElement.prototype.click = () => {};
    get('save').click();
    expect(JSON.parse(await blob.text()).length === 160, 'Full JSON export');
    const invalid = new File([new Uint8Array([255])], 'invalid.csv');
    await get('file').onchange({target: {files: [invalid]}});
    expect(get('save').disabled && summary().includes('UTF-8'), 'Invalid encoding');
    get('demo').click();
    expect(summary() === '3 errors · 1 review', 'Restore demo');
    document.body.textContent = 'PREVIEW_OK';
  } catch (error) { document.body.textContent = String(error); }
}
window.onload = verify;
</script>
"""


@unittest.skipUnless(BROWSER, "Set CATALOG_BROWSER to a compatible browser executable")
class PreviewTests(unittest.TestCase):
    def test_narrow_and_wide_preview(self):
        source = html.escape((ROOT / "docs/index.html").read_text(encoding="utf-8"))
        for width in (390, 1280):
            with self.subTest(width=width), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "preview.html"
                path.write_text(
                    f'<!doctype html><meta charset="utf-8"><body>'
                    f'<iframe width="{width}" height="1200" srcdoc="{source}"></iframe>'
                    + HARNESS, encoding="utf-8",
                )
                run = subprocess.run([
                    BROWSER, "--headless", "--disable-background-networking",
                    f"--user-data-dir={tmp}/profile", "--virtual-time-budget=4000",
                    "--dump-dom", path.as_uri(),
                ], capture_output=True, text=True, timeout=40)
                self.assertEqual(run.returncode, 0, run.stderr[-1000:])
                self.assertIn("<body>PREVIEW_OK</body>", run.stdout[-500:])
