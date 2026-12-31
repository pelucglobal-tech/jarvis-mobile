import hashlib
import shutil
import json
from pathlib import Path
import tempfile
import unittest
from regi007_render import load_manifest, stamp_frame, scene_frame, W, H

MANIFEST=Path(__file__).resolve().parents[1]/"aula-digital/regi007/pilot.json"
class PilotTests(unittest.TestCase):
    def setUp(self):
        self.data=json.loads(MANIFEST.read_text())
    def mutated(self,key,value):
        self.data[key]=value
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.json"
            p.write_text(json.dumps(self.data))
            return load_manifest(p)
    def test_example_copy_preserves_original(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            original=p/"original.txt"; revision=p/"revision.txt"
            original.write_text("Ejemplo ficticio\nValor: 1\n")
            before=hashlib.sha256(original.read_bytes()).hexdigest()
            shutil.copyfile(original, revision)
            revision.write_text("Ejemplo ficticio\nValor: 2\n")
            self.assertTrue(revision.read_text().endswith("Valor: 2\n"))
            self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(),before)
            self.assertTrue(original.read_text().endswith("Valor: 1\n"))
    def test_denies_publish(self):
        with self.assertRaises(ValueError): self.mutated("publish_authorized",True)
    def test_denies_external_actions(self):
        with self.assertRaises(ValueError): self.mutated("external_actions",True)
    def test_denies_music(self):
        with self.assertRaises(ValueError): self.mutated("music","track")
    def test_denies_dense_caption(self):
        self.data["scenes"][0]["caption"]=["x"*80]
        with self.assertRaises(ValueError): self.mutated("scenes",self.data["scenes"])
    def test_frame_timestamps(self):
        self.assertEqual(stamp_frame(24),"00:00:01,000")
        self.assertEqual(stamp_frame(163),"00:00:06,792")
    def test_valid_five_visuals(self):
        m=load_manifest(MANIFEST)
        for i,s in enumerate(m["scenes"]):
            im=scene_frame(s,i,len(m["scenes"]),1.5)
            self.assertEqual(im.size,(W,H))
            self.assertEqual(im.mode,"RGB")

if __name__=="__main__": unittest.main()
