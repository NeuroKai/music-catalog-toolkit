import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
HEADER = "isrc,upc,title,artist,release,version,track_number\n"
A = "USRC12600001,036000291452,Track A,Artist A,Album A,Original,1\n"
B = "USRC12600002,036000291452,Track B,Artist A,Album A,Original,2\n"

class AgentSkillsTests(unittest.TestCase):
    def test_bundled_sources(self):
        for name in ("isrc.py","upc.py","catalog_check.py","royalty.py"):
            self.assertEqual((ROOT/name).read_bytes(),(SKILLS/"music-catalog-toolkit"/"scripts"/name).read_bytes())
        for name in ("isrc.py","upc.py"):
            self.assertEqual((ROOT/name).read_bytes(),(SKILLS/"music-catalog-guard"/"scripts"/name).read_bytes())

    def test_guard_matches_reviewed_snapshot(self):
        manifest = json.loads((ROOT / "verification/guard.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest["sha256"]), {
            "scripts/catalog_guard.py", "scripts/isrc.py", "scripts/upc.py",
            "examples/shared-isrc.csv", "examples/target.csv",
        })
        for name, expected in manifest["sha256"].items():
            with self.subTest(path=name):
                data = (SKILLS / "music-catalog-guard" / name).read_bytes()
                digest = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
                self.assertEqual(digest, expected, "Review the Guard revision in verification/guard.json")

    def test_matching_album_does_not_hide_a_missing_single(self):
        examples = SKILLS / "music-catalog-guard/examples"
        source = (examples / "shared-isrc.csv").read_text(encoding="utf-8")
        target = (examples / "target.csv").read_text(encoding="utf-8")
        check = self.run_guard(source, target)
        self.assertEqual(check.returncode, 1, check.stderr)
        report = json.loads(check.stdout)
        self.assertEqual(report["counts"]["unchanged_observed"], 1)
        self.assertEqual(report["counts"]["missing_from_target"], 1)
        missing = next(item for item in report["findings"] if item["status"] == "missing_from_target")
        self.assertEqual(missing["source_records"], [1])
        self.assertEqual(missing["target_records"], [])
        self.assertEqual(missing["details"]["same_isrc_other_release_candidates"], [1])
        restored = self.run_guard(source, source)
        self.assertEqual(restored.returncode, 0, restored.stderr)
        self.assertEqual(json.loads(restored.stdout)["counts"]["unchanged_observed"], 2)

    def run_guard(self, a, b):
        with tempfile.TemporaryDirectory() as d:
            p, q = pathlib.Path(d)/"a.csv", pathlib.Path(d)/"b.csv"
            p.write_text(a,encoding="utf-8"); q.write_text(b,encoding="utf-8")
            return subprocess.run([sys.executable,str(SKILLS/"music-catalog-guard/scripts/catalog_guard.py"),str(p),str(q)],capture_output=True,text=True)

    def test_guard_repeated_bom_before_quoted_header(self):
        reference = HEADER + A
        quoted = reference.replace("isrc,", '"isrc",', 1)
        baseline = self.run_guard(reference, reference)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        for delimiter in (",", ";", "\t"):
            source = "\ufeff" * 2 + quoted.replace(",", delimiter)
            target = "\ufeff" + quoted.replace(",", delimiter)
            for left, right in ((source, target), (target, source)):
                with self.subTest(delimiter=delimiter, repeated_first=left == source):
                    result = self.run_guard(left, right)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), json.loads(baseline.stdout))
        edited = quoted.replace("Track A", "Track\ufeff A")
        result = self.run_guard("\ufeff\ufeff" + quoted, edited)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["counts"]["metadata_review"], 1)

    def test_same(self):
        p=self.run_guard(HEADER+A+B,HEADER+A+B)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout)["counts"]["unchanged_observed"],2)

    def test_migration_uses_catalog_identifier_headers(self):
        canonical = HEADER + A + B
        baseline = self.run_guard(canonical, canonical)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        for label in ("track_isrc", "TrAcK_IsRc"):
            renamed = canonical.replace("isrc,", label + ",", 1)
            for source, target in ((renamed, canonical), (canonical, renamed)):
                with self.subTest(header=label, source_renamed=source == renamed):
                    result = self.run_guard(source, target)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), json.loads(baseline.stdout))

    def test_migration_rejects_ambiguous_or_partial_isrc_headers(self):
        both = "track_isrc," + HEADER + A.split(",", 1)[0] + "," + A
        unknown = HEADER.replace("isrc,", "track_isrc_extra,") + A
        for value, message in ((both, "Ambiguous column: isrc"),
                               (unknown, "Both ISRC and UPC/EAN columns are required")):
            with self.subTest(message=message):
                result = self.run_guard(value, HEADER + A)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn(message, result.stderr)

    def test_missing(self):
        p=self.run_guard(HEADER+A+B,HEADER+A)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["counts"]["missing_from_target"],1)

    def test_changed(self):
        p=self.run_guard(HEADER+A,HEADER+A.replace("Track A","Changed"))
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["counts"]["metadata_review"],1)

    def test_ambiguous(self):
        p=self.run_guard(HEADER+A+A,HEADER+A)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["counts"]["ambiguous_source"],2)

    def test_invalid(self):
        p=self.run_guard(HEADER+A.replace("036000291452","036000291453"),HEADER+A)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["counts"]["invalid_source"],1)

    def test_bad_header(self):
        self.assertEqual(self.run_guard("title\nA\n",HEADER+A).returncode,2)

    def test_unknown_fields(self):
        p=self.run_guard("isrc,upc\nUSRC12600001,036000291452\n",HEADER+A)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["counts"]["metadata_review"],1)

    def test_equivalent_barcode(self):
        p=self.run_guard(HEADER+A,HEADER+A.replace("036000291452","0036000291452"))
        self.assertEqual(p.returncode,0,p.stderr)

    def test_catalog_skill_smoke(self):
        p=subprocess.run([sys.executable,str(SKILLS/"music-catalog-toolkit/scripts/catalog_check.py"),str(ROOT/"examples/catalog-demo.csv"),"--format","json"],capture_output=True,text=True)
        self.assertIn(p.returncode,(0,1),p.stderr)
        self.assertIsInstance(json.loads(p.stdout),list)
