"""Compare the CLI with the browser script for the same synthetic data."""

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
NODE_CHECK = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const output = {
  items: [], replaceChildren() { this.items = []; },
  appendChild(node) { this.items.push(node); }
};
const csv = { value: fs.readFileSync(process.argv[1], 'utf8') };
const document = {
  getElementById(id) { return {out: output, csv, summary: {}, save: {}, notation: {}}[id]; },
  createElement(tag) {
    assert.ok(['li', 'button'].includes(tag));
    return {
      setAttribute() {},
      appendChild(child) { this.textContent = child.textContent; },
      set innerHTML(_) { throw new Error('Findings must be text'); }
    };
  }
};
const context = { document, output, csv };
vm.createContext(context);
const script = fs.readFileSync('docs/index.html', 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInContext(script, context);
vm.runInContext('run()', context);
const standard = vm.runInContext('JSON.stringify(report)', context);
for (const lang of ['pt', 'es', 'en']) {
  context.lang = lang;
  vm.runInContext('locale = lang; run()', context);
  assert.equal(vm.runInContext('JSON.stringify(report)', context), standard);
  assert.ok(output.items.every(node => !node.textContent.endsWith('undefined')));
}
const result = vm.runInContext(
  'JSON.stringify({findings: checkCatalog(csv.value), visible: output.items.map(node => node.textContent)})',
  context
);
process.stdout.write(result);
"""


@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class BrowserCatalogTests(unittest.TestCase):
    def check_both(self, data, code):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "catalog.csv"
            path.write_bytes(data.encode("utf-8"))
            cli = subprocess.run(
                [sys.executable, str(ROOT / "catalog_check.py"), str(path), "--format", "json"],
                cwd=directory, check=False, capture_output=True, text=True,
            )
            browser = subprocess.run(
                ["node", "-e", NODE_CHECK, str(path)], cwd=ROOT,
                check=False, capture_output=True, text=True,
            )
        self.assertEqual(cli.returncode, code, cli.stderr)
        if code == 2:
            self.assertNotEqual(browser.returncode, 0, browser.stdout)
            self.assertIn("Unable to read catalog", cli.stderr)
            return [], []
        self.assertEqual(browser.returncode, 0, browser.stderr)
        parsed = json.loads(browser.stdout)
        self.assertEqual(parsed["findings"], json.loads(cli.stdout))
        return parsed["findings"], parsed["visible"]

    def test_browser_file_encodings(self):
        script = (ROOT / "docs/index.html").read_text(encoding="utf-8").split("<script>", 1)[1]
        checks = r"""
const assert = require("node:assert/strict");
const text = "title\tisrc\tupc\r\nCanção 🌕\tZZAAA2600001\t036000291452\r\n";
const little = Buffer.from("\ufeff" + text, "utf16le");
for (const bytes of [little, Buffer.from(little).swap16()]) {
  assert.equal(decodeCatalog(bytes), text);
  assert.deepEqual(checkCatalog(decodeCatalog(bytes)), []);
  assert.throws(() => decodeCatalog(bytes.subarray(0, -1)), TypeError);
}
assert.equal(decodeCatalog(Buffer.from(text)), text);
assert.equal(decodeCatalog(Buffer.from("\ufeff" + text)), text);
assert.throws(() => decodeCatalog(little.subarray(2)), TypeError);
assert.throws(() => decodeCatalog(Buffer.from([0xff, 0xfe, 0x00, 0xd8])), TypeError);
assert.throws(() => decodeCatalog(Buffer.from([0xff])), TypeError);
// UTF-32 LE shares UTF-16 LE's two-byte prefix. Neither UTF-32 BOM
// is a supported encoding, and the result must not become a CSV report.
const utf32le = Buffer.from([0xff, 0xfe, 0, 0, 0x74, 0, 0, 0]);
assert.throws(() => decodeCatalog(utf32le), TypeError);
assert.throws(() => decodeCatalog(Buffer.from(utf32le).swap32()), TypeError);

"""
        engine = script.split("const byId =", 1)[0]
        subprocess.run(["node", "-e", engine + checks], check=True, timeout=10)

    def test_quoted_csv_and_bom_in_every_dialect(self):
        for delimiter in (",", ";", "\t"):
            with self.subTest(delimiter=delimiter):
                header = delimiter.join(["Track Title", "album", "isrc", "barcode"])
                record = delimiter.join(['"Track, A; ""Live""\tMix\r\nSecond line"',
                                         "Album", "us-rc1-26-00001", "036000291452"])
                other = delimiter.join(["Track B", "Album", "USRC12600002", "036000291452"])
                results, _ = self.check_both("\ufeff\r\n" + header + "\r\n" + record + "\r\n" + other, 0)
                self.assertEqual(results, [])

    def test_spreadsheet_separator_directive(self):
        for sep, line, newline in [
            (",", "sep=,", "\n"), (";", "sep=;", "\r\n"),
            (";", '"SEP=;"', "\r\n"), ("\t", "sep=\t", "\r"),
        ]:
            with self.subTest(line=line):
                header = sep.join(["title", "isrc", "upc"])
                row = sep.join(['"First; Light"', "ZZAAA2600001", "036000291452"])
                data = "\ufeff" + newline.join([line, header, row])
                self.assertEqual(self.check_both(data, 0)[0], [])
                findings, _ = self.check_both(data + newline + "short", 1)
                self.assertEqual(findings, [{"severity": "error", "message": "Malformed CSV record 3"}])

    def test_repeated_leading_boms(self):
        clean = "isrc;upc\nZZAAA2600001;036000291452\n"
        for directive in ("", "sep=;\n"):
            with self.subTest(directive=directive):
                self.assertEqual(self.check_both("\ufeff\ufeff" + directive + clean, 0)[0], [])
        findings, _ = self.check_both("isrc;\ufeffupc\nZZAAA2600001;036000291452\n", 1)
        self.assertEqual(findings, [{"severity": "error", "message": "Missing required columns: upc"}])

    def test_separator_must_be_standalone_and_match_header(self):
        for line in ("sep=;", "sep=|", "sep=,extra", "sep=,\nsep=,"):
            with self.subTest(line=line):
                findings, _ = self.check_both(line + "\nisrc,upc\nZZAAA2600001,036000291452", 1)
                self.assertIn("Missing required columns", findings[0]["message"])

    def test_scientific_barcode_keeps_original_error(self):
        results, _ = self.check_both("isrc,barcode\nZZAAA2600001,3.60E+10\n", 1)
        self.assertEqual(results, [{"severity": "error", "message": "row 2: invalid UPC 3.60E+10"}])

    def test_shipped_catalogs_and_aliases(self):
        examples = ROOT / "examples"
        expected = json.loads((examples / "catalog-demo.report.json").read_text(encoding="utf-8"))
        for name, status, findings in (
            ("catalog-demo.csv", 1, expected),
            ("catalog-demo-semicolon.csv", 0, []),
        ):
            with self.subTest(name=name):
                data = (examples / name).read_text(encoding="utf-8")
                actual, _ = self.check_both(data, status)
                self.assertEqual(actual, findings)
                self.assertIn(data.rstrip(), (ROOT / "docs/index.html").read_text(encoding="utf-8"))
        data = (examples / "catalog-demo-semicolon.csv").read_text(encoding="utf-8")
        conflict, _ = self.check_both(data.replace("demo-01", "demo-02", 1), 1)
        self.assertEqual(len(conflict), 1)
        self.assertIn("shared by different releases", conflict[0]["message"])
        missing, _ = self.check_both(data.replace("ISRC", "track_isrc_extra"), 1)
        self.assertEqual(missing[0]["message"], "Missing required columns: isrc")

    def test_single_and_album(self):
        data = (ROOT / "examples/single-album.csv").read_text(encoding="utf-8")
        self.assertIn(data.rstrip(), (ROOT / "docs/index.html").read_text(encoding="utf-8"))
        findings, _ = self.check_both(data, 0)
        self.assertEqual([item["severity"] for item in findings], ["review"])
        self.assertIn("ISRC ZZAAA2600001", findings[0]["message"])
        conflict, _ = self.check_both(data.replace("5901234123457", "036000291452"), 1)
        self.assertEqual(conflict[1:], findings)
        self.assertEqual(conflict[0]["severity"], "error")
        self.assertIn("shared by different releases", conflict[0]["message"])

    def test_equivalent_upc_and_ean(self):
        header = "title,release_id,isrc,upc\n"
        first = "A,demo-01,ZZAAA2600001,036000291452\n"
        second = "B,demo-02,ZZAAA2600002,0036000291452\n"
        for data, status, severity in (
            (first + second, 1, "error"),
            (second + first, 1, "error"),
            (first + second.replace("demo-02", "demo-01"), 0, None),
            (first + second.replace("demo-02", ""), 0, "review"),
            (first + second.replace("0036000291452", "0036000291453"), 1, "error"),
        ):
            with self.subTest(data=data):
                actual, _ = self.check_both(header + data, status)
                self.assertEqual([v["severity"] for v in actual], [severity] if severity else [])
                if severity and "0036000291453" not in data:
                    self.assertIn("0036000291452 / 036000291452", actual[0]["message"])

    def test_documented_release_and_track_header_mapping(self):
        rules = (ROOT / "docs/rules.md").read_text(encoding="utf-8")
        section = rules.split("### Map release and track titles before validation", 1)[1]
        section = section.split("## Findings", 1)[0]
        samples = section.split("```csv\n")[1:]
        self.assertEqual(len(samples), 2)
        before, after = (sample.split("```", 1)[0] for sample in samples)
        self.assertEqual(before.splitlines()[1:], after.splitlines()[1:])
        for data, status, severity, message in (
            (before, 0, "review", "incomplete release identity"),
            (after, 1, "error", "shared by different releases"),
        ):
            actual, _ = self.check_both(data, status)
            self.assertEqual([item["severity"] for item in actual], [severity])
            self.assertIn(message, actual[0]["message"])

    def test_release_and_track_export(self):
        rules = (ROOT / "docs/rules.md").read_text(encoding="utf-8")
        section = rules.split("### Release UPC and Track ISRC", 1)[1]
        data = section.split("```csv\n", 1)[1].split("```", 1)[0]
        self.assertEqual(self.check_both(data, 0)[0], [])
        conflict = data.replace("Paper Sun,036000291452,Last", "Night Sky,036000291452,Last")
        findings, _ = self.check_both(conflict, 1)
        self.assertEqual(findings, [{
            "severity": "error",
            "message": "UPC 036000291452 shared by different releases: Night Sky, Paper Sun",
        }])
        missing = data.replace("ZZAAA2600002", "").replace("Track ISRC", " track ISRC ")
        self.assertEqual(self.check_both(missing, 1)[0], [
            {"severity": "error", "message": "Last Light: missing ISRC"},
        ])

    def test_release_and_track_headers_require_exact_unambiguous_names(self):
        data = "Release UPC;Track ISRC\n036000291452;ZZAAA2600001\n"
        for header, field, value in (("upc", "upc", "036000291452"), ("track_isrc", "isrc", "ZZAAA2600001")):
            with self.subTest(header=header):
                duplicate = header + ";" + data.replace("\n", "\n" + value + ";", 1)
                findings, _ = self.check_both(duplicate, 1)
                self.assertEqual(findings[0]["message"], "Ambiguous columns: " + field)
        partial = data.replace("Release UPC", "Release UPC status").replace("Track ISRC", "Track ISRC notes")
        self.assertEqual(self.check_both(partial, 1)[0][0]["message"], "Missing required columns: isrc, upc")

    def test_track_isrc_alias(self):
        for header in ("track_isrc", "Track_ISRC"):
            with self.subTest(header=header):
                data = f"title,{header},upc\nMorning,ZZAAA2600001,036000291452\n"
                findings, _ = self.check_both(data, 0)
                self.assertEqual(findings, [])

    def test_conflicting_isrc_headers(self):
        for headers in ("isrc,track_isrc", "TRACK_ISRC,ISRC"):
            with self.subTest(headers=headers):
                data = f"title,{headers},upc\nMorning,ZZAAA2600001,ZZAAA2600002,036000291452\n"
                findings, _ = self.check_both(data, 1)
                self.assertEqual(findings, [{"severity": "error", "message": "Ambiguous columns: isrc"}])

    def test_release_title_alias(self):
        rows = ('"Sol, ao vivo",Luz,ZZAAA2600001,036000291452\n'
                'Eco,Outro,ZZAAA2600003,036000291452\n')
        for header in ("release title", "release_title", "Release_Title"):
            with self.subTest(header=header):
                data = f"track title,{header},isrc,barcode\n" + rows
                findings, _ = self.check_both(data, 1)
                self.assertEqual(findings, [{
                    "severity": "error",
                    "message": "UPC 036000291452 shared by different releases: Luz, Outro",
                }])
                clean, _ = self.check_both(data.replace("Outro", "Luz"), 0)
                self.assertEqual(clean, [])

    def test_release_title_matching_and_precedence(self):
        data = ("release_id,release_title,isrc,barcode\n"
                "demo-01,Luz,ZZAAA2600001,036000291452\n"
                "demo-01,Outro,ZZAAA2600003,036000291452\n")
        clean, _ = self.check_both(data, 0)
        self.assertEqual(clean, [])
        ambiguous, _ = self.check_both(data.replace("release_id", "album"), 1)
        self.assertEqual(ambiguous, [{"severity": "error", "message": "Ambiguous columns: release"}])
        near_match, _ = self.check_both(data.replace("release_id", "release_title_note"), 1)
        self.assertIn("shared by different releases", near_match[0]["message"])

    def test_schema_and_bad_width(self):
        for data, message in (
            ("title;isrc\nA;USRC12600001\n", "Missing required columns: upc"),
            ("title,isrc,upc,barcode\n", "Ambiguous columns: upc"),
            ("title,isrc,upc\n", "Catalog contains no data rows"),
            ("title,isrc,upc\nA,USRC12600001,036000291452,unexpected\n", "Malformed CSV record 2"),
            ("title,isrc,upc\nA,USRC12600001\n", "Malformed CSV record 2"),
        ):
            with self.subTest(message=message):
                results, _ = self.check_both(data, 1)
                self.assertEqual(results, [{"severity": "error", "message": message}])

    def test_duplicate_review_and_errors(self):
        head = "title,release_id,isrc,upc\n"
        a = "A,first,USRC12600001,036000291452\n"
        b = ",,USRC12600001,036000291452\n"
        reviews, _ = self.check_both(head + a + b, 0)
        self.assertEqual([item["severity"] for item in reviews], ["review", "review"])
        self.assertIn("(untitled)", reviews[1]["message"])
        errors, _ = self.check_both(head + a + b.replace(",,", ",second,"), 1)
        self.assertEqual([item["severity"] for item in errors], ["error", "review"])

    def test_group_lines_use_record_starts_and_keep_json_unchanged(self):
        head = "sep=;\r\ntitle;release_id;isrc;upc\r\n"
        row = '"Two\r\nlines";first;USRC12600001;036000291452\r\n'
        for release, status in [("second", 1), ("", 0)]:
            other = row.replace("first", release).replace("036000", "0036000")
            report, visible = self.check_both(head + row + other, status)
            self.assertEqual(len(report), 2)
            for item, text in zip(report, visible):
                self.assertEqual(text, f"[{item['severity']}] Lines 3, 5 · {item['message']}")
        report, visible = self.check_both(head + row * 11, 0)
        self.assertEqual(len(report), 1)
        self.assertIn("Lines 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, … · ISRC ", visible[0])

    def test_malformed_quoting_and_non_ascii_identifier(self):
        header = "title,isrc,upc\n"
        for tail in ('"Unclosed,USRC12600001,036000291452',
                     '"Quoted"x,USRC12600001,036000291452'):
            with self.subTest(tail=tail):
                self.check_both(header + tail, 2)
        errors, _ = self.check_both(header + 'Unicode,USRC1260000١,03600029145²\n', 1)
        self.assertEqual(len(errors), 2)
        self.assertTrue(all(item["message"].startswith("Unicode: invalid") for item in errors))

    def test_preview_source_lines_do_not_change_export(self):
        for newline in ("\n", "\r\n", "\r"):
            with self.subTest(newline=newline):
                data = newline.join([
                    "sep=;", "title;isrc;upc", "First Light;ZZAAA2600001;", "",
                    '"Two', 'lines";ZZAAA2600002;036000291452',
                    "First Light;ZZAAA2600003;", "Incomplete;row",
                ])
                report, visible = self.check_both(data, 1)
                self.assertEqual(report[0]["message"], "First Light: missing UPC")
                self.assertEqual(report[0], report[1])
                self.assertEqual(visible, [
                    "[error] Line 3 · First Light: missing UPC",
                    "[error] Line 7 · First Light: missing UPC",
                    "[error] Line 8 · Malformed CSV record",
                ])

    def test_browser_reports_untrusted_text_literally(self):
        errors, visible = self.check_both(
            'title,isrc,upc\n"<Track & notes>",USRC12600001,\n', 1
        )
        self.assertEqual(visible, ["[error] Line 2 · " + errors[0]["message"]])
        self.assertIn("<Track & notes>", visible[0])
