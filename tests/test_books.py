# SPDX-License-Identifier: GPL-3.0-or-later
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from book_model import load
from template import render,NS
PROFILE=ROOT/'books/bifurcate-software/book.json'

class Books(unittest.TestCase):
    def test_exact_accounting_and_independent_credit_controls(self):
        p=load(PROFILE);self.assertEqual(len(p['events']),27)
        self.assertEqual(p['expected']['functionalTotals']['netIncome'],'17.55')
        self.assertNotEqual(p['valuations'][0]['rate'],'1')
        self.assertEqual(len(p['commodities']),2)
    def test_hierarchy_and_generated_native_example(self):
        p=load(PROFILE);r=E.fromstring(render(PROFILE));nodes=r.findall('{'+NS['gnc']+'}account')
        self.assertEqual(len(nodes),len(p['accounts'])+1)
        self.assertEqual(render(PROFILE),(ROOT/'books/bifurcate-software/bifurcate.gnucash-xea').read_bytes())
        for node in nodes[1:]:self.assertIsNotNone(node.find('{'+NS['act']+'}parent'))
    def test_git_sources_are_submodules_not_vendored_copies(self):
        d=json.loads((ROOT/'sources.lock.json').read_text())
        for r in d['git']:
            sha=subprocess.check_output(['git','-C',str(ROOT/r['path']),'rev-parse','HEAD'],text=True).strip();self.assertEqual(sha,r['commit'])
            stage=subprocess.check_output(['git','-c','safe.directory='+str(ROOT),'-C',str(ROOT),'ls-files','--stage',r['path']],text=True);self.assertTrue(stage.startswith('160000 '))
            for f in r['references']:self.assertEqual(hashlib.sha256((ROOT/r['path']/f['path']).read_bytes()).hexdigest(),f['sha256'])
        self.assertTrue(d['documents'])
    def test_original_and_chronology_are_enforced(self):
        p=json.loads(PROFILE.read_text());p['events'][0]['metadata']['original']='future'
        self.reject(p)
        p=json.loads(PROFILE.read_text());p['events'][4]['date']='2025-01-01';self.reject(p)
    def test_inconsistent_valuation_and_unbalanced_post_are_rejected(self):
        p=json.loads(PROFILE.read_text());p['events'][0]['legs'][0]['quantity']='50';self.reject(p)
        p=json.loads(PROFILE.read_text());p['events'][0]['legs'][0]['value']='51';self.reject(p)
    def test_cash_and_placeholder_post_are_rejected(self):
        p=json.loads(PROFILE.read_text());p['events'][0]['metadata']['cashMovement']=True;self.reject(p)
        p=json.loads(PROFILE.read_text());p['events'][0]['legs'][0]['account']='1200';self.reject(p)
    def reject(self,p):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'invalid.json';path.write_text(json.dumps(p))
            with self.assertRaises(ValueError):load(path)

if __name__=='__main__':unittest.main()
