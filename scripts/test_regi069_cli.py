import copy
from datetime import date
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from regi069_cli import ROOT, demo_request, prepare_snapshots, run_request, verify_origins, verify_output, read_json
import regi026_knowledge_queue as queue
from regi033_review_cards import materialize

class IntegratedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.temp.name)
        cls.corpus=cls.root/"corpus"
        cls.corpus.mkdir()
        with patch.object(queue,"utc_today",return_value=date(2027,1,2)):
            cls.materialized=materialize(cls.corpus)
    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()
    def setUp(self):
        self.req=demo_request()
        self.tmp=tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(self.tmp.cleanup)
        self.out=Path(self.tmp.name)/"out"
    def run_case(self, ref=date(2027,1,2)):
        return run_request(self.req,self.corpus,self.out,reference_date=ref)

    def test_origins(self):
        self.assertEqual(len(verify_origins()["entries"]),24)

    def test_integrated_valid(self):
        r=self.run_case()
        self.assertEqual(r["matches"],[1,1,0])
        self.assertEqual(r["planned_units"],2)
        self.assertEqual(r["artifact_matches"],7)
        self.assertEqual(r["approval"],"NO_EVALUADA")
        self.assertEqual(r["executed_units"],0)
        self.assertTrue(verify_output(self.out)["integrity_matches"])

    def test_preserved_corpus_is_read_only(self):
        before={p.name:p.read_bytes() for p in self.corpus.iterdir()}
        self.run_case()
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.corpus.iterdir()})

    def test_tampered_output(self):
        self.run_case()
        (self.out/"knowledge.json").write_text("changed")
        r=verify_output(self.out)
        self.assertFalse(r["integrity_matches"])
        self.assertEqual(r["physical_counts"]["CAMBIADO"],1)

    def test_missing_output(self):
        self.run_case()
        (self.out/"capacity.json").unlink()
        self.assertFalse(verify_output(self.out)["integrity_matches"])

    def test_manifest_tamper(self):
        self.run_case()
        p=self.out/"manifest.json"
        p.write_text(p.read_text()+" ")
        with self.assertRaises(ValueError): verify_output(self.out)

    def test_expired_refs_not_returned(self):
        r=self.run_case(date(2027,4,1))
        self.assertEqual(r["matches"],[0,0,0])

    def test_missing_estimate_fails_before_output(self):
        del self.req["estimates"]["DOC"]
        with self.assertRaises(ValueError): self.run_case()
        self.assertFalse(self.out.exists())

    def test_unrecommended_estimate_rejected(self):
        self.req["estimates"]["TRAIN"]={"units":1,"minutes_per_unit":5,"estimated_eur_cents":0}
        with self.assertRaises(ValueError): self.run_case()

    def test_unknown_cost_not_planned(self):
        self.req["estimates"]["DOC"]["estimated_eur_cents"]=None
        self.run_case()
        data=read_json(self.out/"capacity.json")
        doc=next(j for j in data["jobs"] if j["id"]=="DOC")
        self.assertEqual(doc["planned_units"],0)
        self.assertEqual(doc["exclusion"],"cost_unknown")

    def test_existing_directory_unchanged(self):
        self.out.mkdir()
        p=self.out/"sentinel"
        p.write_text("unchanged")
        with self.assertRaises(FileExistsError): self.run_case()
        self.assertEqual(p.read_text(),"unchanged")

    def test_invalid_classification(self):
        self.req["classification"]="REAL"
        with self.assertRaises(ValueError): self.run_case()

    def test_invalid_query(self):
        self.req["queries"][0]["department"]="D13"
        with self.assertRaises(ValueError): self.run_case()

    def test_reproducibility(self):
        a=self.run_case()
        original=self.out
        self.out=original.parent/"out2"
        b=self.run_case()
        self.assertEqual(a,b)
        self.assertEqual({p.name:p.read_bytes() for p in original.iterdir()},
                         {p.name:p.read_bytes() for p in self.out.iterdir()})

    def test_snapshot_layout(self):
        self.assertEqual(prepare_snapshots(self.out),9)

    def test_reject_duplicate_json(self):
        p=self.out.parent/"bad.json"
        p.write_text('{"a":1,"a":2}')
        with self.assertRaises(ValueError): read_json(p)

if __name__=="__main__":
    unittest.main()
