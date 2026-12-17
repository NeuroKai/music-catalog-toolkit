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

    def run_guard(self, a, b):
        with tempfile.TemporaryDirectory() as d:
            p, q = pathlib.Path(d)/"a.csv", pathlib.Path(d)/"b.csv"
            p.write_text(a,encoding="utf-8"); q.write_text(b,encoding="utf-8")
            return subprocess.run([sys.executable,str(SKILLS/"music-catalog-guard/scripts/catalog_guard.py"),str(p),str(q)],capture_output=True,text=True)

    def test_same(self):
        p=self.run_guard(HEADER+A+B,HEADER+A+B)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout)["counts"]["unchanged_observed"],2)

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
