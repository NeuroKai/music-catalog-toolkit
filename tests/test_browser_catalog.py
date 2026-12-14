import pathlib
import shutil
import subprocess
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
class BrowserCatalogTests(unittest.TestCase):
    def test_browser_csv_and_identifier_checks(self):
        js = r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const code=fs.readFileSync('docs/index.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1].replace(/run\(\);\s*$/,'');
const c=vm.createContext({});vm.runInContext(code,c);
const check=s=>{c.input=s;return JSON.parse(vm.runInContext('JSON.stringify(checkCatalog(input))',c))};
assert.strictEqual(check('title,release,isrc,upc\n"Track, A",Album,USRC12600001,036000291452').length,0);
assert.strictEqual(check('title;release;isrc;upc\n"Track; A";Album;USRC12600001;036000291452').length,0);
assert.strictEqual(check('title,release,isrc,upc\n"Track\nA",Album,USRC12600001,036000291452').length,0);
assert.strictEqual(check('title,release,isrc,upc\nA,R,USRC12600001,036000291453')[0].severity,'error');
const duplicate=check('title,release,release_id,isrc,upc\nA,R,X,USRC12600001,036000291452\nB,R,Y,USRC12600002,036000291452');
assert(duplicate.some(x=>x.severity==='error'&&x.message.includes('different releases')));
assert(check('title,release,isrc,upc\nA,R,USRC12600001,036000291452\nB,R,USRC12600001,036000291452').some(x=>x.severity==='review'));
assert.throws(()=>check('title,isrc,upc\n"broken,USRC12600001,036000291452'));
"""
        subprocess.run(["node", "-e", js], cwd=ROOT, check=True)
