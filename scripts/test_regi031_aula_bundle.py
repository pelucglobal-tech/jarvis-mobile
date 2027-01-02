"""Actual public draft assets, content-addressed package and negative tests."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from regi031_aula_bundle import ROOT, INPUTS, CORRECTIONS, build_bundle, validate, write_bundle, sha


class BundleTests(unittest.TestCase):
    def test_actual_bundle_three_lessons(self):
        blob,manifest=build_bundle(ROOT)
        self.assertEqual(len(manifest["lessons"]),3)
        self.assertEqual(sum(r["corrected_editorial_observation"] for r in manifest["lessons"]),2)
        self.assertEqual(sum(r["blocks"] for r in manifest["lessons"]),93)
        with ZipFile(io.BytesIO(blob)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),8)
            self.assertEqual(json.loads(z.read("MANIFEST.json")),manifest)
            for lesson in manifest["lessons"]:
                i=lesson["id"]
                md=z.read(i+"/guion_BORRADOR.md")
                srt=z.read(i+"/subtitulos_PROVISIONALES.srt")
                self.assertEqual(sha(md),lesson["output_script_sha256"])
                self.assertEqual(sha(srt),lesson["output_captions_sha256"])
                validate(i,md.decode(),srt.decode())
                if i in CORRECTIONS:
                    _,old,new=CORRECTIONS[i]
                    self.assertNotIn(old,md.decode())
                    self.assertIn(new,md.decode())
                self.assertFalse(any(x.endswith((".mp4",".wav",".mp3")) for x in z.namelist()))
    def test_no_permissions(self):
        _,m=build_bundle(ROOT)
        for k in ("publishing_authorized","sales_enabled","rights_verified","human_editorial_approved","human_audio_sync_verified","rendered_media"):
            self.assertIs(m[k],False)
        self.assertIs(m["owner_review_required"],True)
        self.assertEqual((m["ai_calls"],m["external_actions"],m["spending_eur"]),(0,0,0))
    def test_byte_reproducibility(self):
        self.assertEqual(build_bundle(ROOT)[0],build_bundle(ROOT)[0])
    def test_repeated_run_reuses_output(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            first=write_bundle(folder)
            second=write_bundle(folder)
            self.assertTrue(first["created"])
            self.assertFalse(second["created"])
            self.assertEqual(first["sha256"],second["sha256"])
            self.assertEqual(len(list(folder.iterdir())),1)
    def test_conflicting_existing_file_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            out=write_bundle(folder)
            path=folder/out["name"]
            path.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                write_bundle(folder)
            self.assertEqual(path.read_bytes(),b"bad")
    def test_symlink_output_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            out=write_bundle(folder)
            path=folder/out["name"]
            path.unlink()
            path.symlink_to(folder/"absent")
            with self.assertRaises(ValueError):
                write_bundle(folder)
    def test_changed_source_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for paths in INPUTS.values():
                for p in paths:
                    target=root/p
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes((ROOT/p).read_bytes())
            input_path=root/INPUTS["AULA-027"][0]
            input_path.write_bytes(input_path.read_bytes()+b"\n")
            with self.assertRaisesRegex(ValueError,"input_hash_changed"):
                build_bundle(root)
    def test_source_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=INPUTS["AULA-025"][0]
            target=root/p
            target.parent.mkdir(parents=True)
            target.symlink_to(ROOT/p)
            with self.assertRaises(ValueError):
                build_bundle(root)
    def test_revisions_not_written_back(self):
        before={p:(ROOT/p).read_bytes() for paths in INPUTS.values() for p in paths}
        build_bundle(ROOT)
        self.assertEqual(before,{p:(ROOT/p).read_bytes() for p in before})
    def test_missing_output_directory_rejected(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
            write_bundle(Path(d)/"missing")
