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
    const select = frame.contentWindow.selectLanguage;
    const original = get('csv').value;
    for (const [lang, name, totals, error, title] of [
      ['pt', 'Exemplo válido', '3 erros · 1 revisão', 'UPC inválido', 'Validador de catálogo musical · ISRC e UPC/EAN'],
      ['es', 'Ejemplo válido', '3 errores · 1 revisión', 'UPC inválido', 'Validador de catálogo musical · ISRC y UPC/EAN'],
      ['en', 'Clean example', '3 errors · 1 review', 'invalid UPC', 'Music Catalog Validator · ISRC and UPC/EAN checker'],
    ]) {
      select(lang);
      const install = {pt: 'instalar-sem-ativar-o-ambiente-virtual',
                       es: 'instalar-sin-activar-el-entorno-virtual', en: 'install-without-activation'};
      expect(get('install').hash === '#' + install[lang], 'Installation guide language ' + lang);
      expect(doc.title === title + ' | NeuroKai', 'Validator tab title ' + lang);
      expect(get('clean').textContent === name, 'Translated sample button');
      expect(get('csv').value === original, 'Catalog changed on language selection');
      expect(summary() === totals && get('out').textContent.includes(error), 'Localized report');
      const line = {en: 'Line', pt: 'Linha', es: 'Línea'}[lang];
      expect(get('out').firstChild.textContent.includes(line + ' 5 · '), 'Localized source line ' + lang);
      expect(get('out').lastChild.textContent.includes(line + 's 2, 4 · ISRC '), 'Localized ISRC lines ' + lang);
      const warning = get('out').lastChild.querySelector('button');
      warning.click();
      const marks = get('marks').children;
      expect(marks.length === 2 && marks[0].classList.contains('review'), 'Both ISRC matches');
      expect(get('where').textContent === line + ' 2 · 1/2', 'First match');
      expect(marks[1].offsetTop - marks[0].offsetTop === 48, 'Skip unrelated line');
      const next = get('next'), prev = get('prev');
      expect(doc.activeElement === next, 'Focus the next match after opening a multi-line finding');
      next.click();
      expect(doc.activeElement === next, 'Keep focus at the last match');
      expect(get('where').textContent === line + ' 4 · 2/2', 'Second match');
      expect(next.getAttribute('aria-disabled') === 'true', 'Announce last match');
      next.click();
      expect(get('where').textContent === line + ' 4 · 2/2', 'Ignore next at last match');
      prev.focus();
      prev.click();
      expect(doc.activeElement === prev, 'Keep focus at the first match');
      expect(prev.getAttribute('aria-disabled') === 'true', 'Announce first match');
      prev.click();
      expect(get('where').textContent === line + ' 2 · 1/2', 'Ignore previous at first match');
      expect(marks[0].classList.contains('current'), 'Return to first match');
      get('dismiss').click();
      expect(get('locator').hidden && !marks.length && get('csv').value === original, 'Dismiss');
      expect(doc.activeElement === warning, 'Return focus to finding');
      get('out').firstChild.querySelector('button').click();
      expect(marks.length === 1 && marks[0].classList.contains('error'), 'Single error');
      expect(doc.activeElement === get('dismiss'), 'Focus dismissal after opening a single-line finding');
      expect(doc.documentElement.scrollWidth <= frame.clientWidth, 'Localized overflow');
    }
    const same = 'ZZAAA2600001;036000291452';
    get('csv').value = 'sep=;\ntitle;isrc;upc\n"two\nlines";' + same + '\n'.repeat(40) + 'last;' + same;
    get('validate').click();
    get('out').lastChild.querySelector('button').click();
    expect(get('marks').firstChild.offsetHeight === 48, 'Highlight whole multiline record');
    get('next').click();
    expect(get('where').textContent === 'Line 44 · 2/2' && get('csv').scrollTop > 0, 'Scroll to distant match');
    get('csv').dispatchEvent(new Event('input'));
    expect(get('locator').hidden && !get('marks').children.length, 'Clear on edit');
    get('demo').click();
    expect(get('offline').getAttribute('href') === './index.html', 'Offline source must be static');
    expect(get('notation').hidden, 'No notation hint for a bad check digit');
    const sample = 'title;isrc;upc\nFirst Light;ZZAAA2600001;3,60e+10';
    get('csv').value = sample;
    get('validate').click();
    for (const [lang, phrase] of [['pt', 'notação científica'], ['es', 'notación científica'], ['en', 'scientific notation']]) {
      select(lang);
      expect(!get('notation').hidden && get('notation').textContent.includes(phrase), 'Localized barcode advice');
      expect(get('roundtrip').href === 'https://neurokai.github.io/music-catalog-toolkit/roundtrip.html#' + lang, 'Sample link');
      expect(get('csv').value === sample && doc.documentElement.scrollWidth <= frame.clientWidth, 'Unchanged input and layout');
    }
    get('csv').value = 'title,isrc,barcode\n3.60E+10,ZZAAA2600001,123';
    get('csv').dispatchEvent(new Event('input'));
    expect(get('notation').hidden, 'Hide stale advice on edit');
    get('validate').click();
    expect(get('notation').hidden, 'Ignore scientific notation in a title');
    get('csv').value = sample.replace('3,60e+10', '3.60E+10');
    get('validate').click();
    expect(!get('notation').hidden, 'Decimal point in scientific notation');
    get('single').click();
    expect(summary() === '0 errors · 1 review', 'Same recording on two releases');
    select('pt');
    expect(summary() === '0 erros · 1 revisão' && get('single').textContent === 'Single + álbum', 'Single PT');
    select('es');
    expect(summary() === '0 errores · 1 revisión' && get('single').textContent === 'Sencillo + álbum', 'Single ES');
    select('en');
    get('clean').click();
    expect(summary() === '0 errors · 0 reviews', 'Clean demo');
    get('csv').value = get('csv').value.replace('demo-01', 'demo-02');
    get('csv').dispatchEvent(new Event('input'));
    expect(get('save').disabled, 'Stale report');
    select('es');
    expect(get('save').disabled, 'Language selection must not revive an edited report');
    select('en');
    get('validate').click();
    expect(summary() === '1 error · 0 reviews', 'Release conflict');
    get('clear').click();
    expect(!get('csv').value && get('save').disabled, 'Clear');
    // Keep fixture reads independent of browser file I/O under a virtual clock.
    const loadBytes = (data, name) => get('file').onchange({target: {files: [
      {name, size: data.byteLength, arrayBuffer: async () => data.buffer}
    ]}});
    const catalog = new TextEncoder().encode('isrc,upc\n' + ',\n'.repeat(80));
    await loadBytes(catalog, 'synthetic.csv');
    expect(get('out').children.length === 100, 'Visible findings limit');
    const source = get('source');
    expect(source.textContent === 'Source file: synthetic.csv', 'Show loaded file name');
    expect(source.getAttribute('role') === 'status', 'Expose file status');
    expect(get('csv').getAttribute('aria-describedby').split(' ').includes('source'), 'Name describes the editor');
    const second = 'outra-faixa & teste.csv';
    await loadBytes(catalog, second);
    expect(source.textContent === 'Source file: ' + second, 'Distinguish identical reports');
    select('es');
    expect(source.textContent === 'Archivo de origen: outra-faixa & teste.csv', 'Localized source in Spanish');
    let blob;
    frame.contentWindow.URL.createObjectURL = data => { blob = data; return 'about:blank'; };
    frame.contentWindow.HTMLAnchorElement.prototype.click = () => {};
    select('pt');
    expect(source.textContent === 'Arquivo de origem: outra-faixa & teste.csv', 'Localized source in Portuguese');
    get('save').click();
    const json = await blob.text();
    const data = JSON.parse(json);
    expect(data.length === 160 && data[0].message === 'row 2: missing UPC', 'Full English export');
    expect(!json.includes(second), 'File name stays out of JSON');
    await loadBytes(Uint8Array.of(255), 'unreadable.csv');
    expect(source.textContent.endsWith(second), 'Keep old editor source when the new file fails to load');
    get('demo').click();
    expect(!source.textContent, 'Example removes file source');
    await loadBytes(catalog, 'synthetic.csv');
    get('clear').click();
    expect(!source.textContent, 'Clear removes file source');
    select('en');
    const tsv = 'title\tisrc\tupc\nSol\tZZAAA2600001\t036000291452';
    const bytes = Uint8Array.from([255, 254, ...Array.from(tsv, c => [c.charCodeAt(0), 0]).flat()]);
    await loadBytes(bytes);
    expect(get('csv').value === tsv && summary() === '0 errors · 0 reviews', 'Unicode text');
    const utf32le = Uint8Array.from([255, 254, 0, 0, ...Array.from(tsv, c => [c.charCodeAt(0), 0, 0, 0]).flat()]);
    const utf32be = Uint8Array.from([0, 0, 254, 255, ...Array.from(tsv, c => [0, 0, 0, c.charCodeAt(0)]).flat()]);
    for (const unsupported of [utf32le, utf32be]) {
      await loadBytes(unsupported);
      expect(get('save').disabled && summary().includes('Could not read'), 'Unsupported UTF-32 is a read error');
    }
    await loadBytes(bytes);
    expect(summary() === '0 errors · 0 reviews' && !get('save').disabled, 'Recover with UTF-16');
    await loadBytes(bytes.slice(0, -1));
    expect(get('save').disabled && summary().includes('UTF-16'), 'Truncated Unicode text');
    await loadBytes(Uint8Array.of(255), 'invalid.csv');
    expect(get('save').disabled && summary().includes('UTF-8'), 'Invalid encoding');
    select('es');
    expect(get('save').disabled && summary().includes('No se pudo abrir'), 'Translated read error');
    const pending = loadBytes(bytes);
    select('pt');
    expect(summary().includes('Lendo arquivo') && get('save').disabled, 'Reading in Portuguese');
    await pending;
    expect(summary() === '0 erros · 0 revisões' && !get('save').disabled, 'Read survives language switch');
    const stale = loadBytes(bytes);
    get('csv').value = 'isrc,upc\n"unfinished';
    get('csv').dispatchEvent(new Event('input'));
    select('en');
    await stale;
    expect(summary().includes('Edited') && get('csv').value.endsWith('unfinished'), 'Edit wins');
    get('validate').click();
    select('es');
    expect(get('save').disabled && summary().includes('comillas sin cerrar'), 'Translated CSV error');
    select('en');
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
    def test_shared_example_links(self):
        url = (ROOT / "docs/index.html").as_uri()
        for suffix, expected in (
            ("?example=clean", "0 errors · 0 reviews"),
            ("?example=clean#pt", "0 erros · 0 revisões"),
            ("?example=clean#es", "0 errores · 0 revisiones"),
            ("?example=single", "0 errors · 1 review"),
            ("?example=single&extra=1#pt", "0 erros · 1 revisão"),
            ("?extra=1&example=single#es", "0 errores · 1 revisión"),
            ("?other=single&example=unknown", "3 errors · 1 review"),
        ):
            with self.subTest(suffix=suffix), tempfile.TemporaryDirectory() as tmp:
                run = subprocess.run([
                    BROWSER, "--headless", "--disable-background-networking",
                    f"--user-data-dir={tmp}/profile", "--dump-dom", url + suffix,
                ], capture_output=True, text=True, timeout=40, check=True)
                self.assertIn(f'>{expected}</div>', run.stdout)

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
