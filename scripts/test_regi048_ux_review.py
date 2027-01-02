import copy
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from regi048_ux_review import BASE,FILES,ux_review
from regi_internal_executor import ROOT,audit_accessibility_review

class StaticUXTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        (self.root/BASE).mkdir(parents=True)
        loader=(ROOT/BASE/"regi-hq-loader.js").read_text()
        self.image_names=sorted(set(re.findall(r"['\"](\./[^'\"]+\.webp)['\"]",loader)))
        self.assertGreaterEqual(len(self.image_names),2)
        for name in FILES+tuple(src[2:] for src in self.image_names):
            shutil.copyfile(ROOT/BASE/name,self.root/BASE/name)
        self.fixture=audit_accessibility_review()

    def edit(self,name,old,new):
        path=self.root/BASE/name
        text=path.read_text()
        self.assertIn(old,text)
        path.write_text(text.replace(old,new,1))

    def change_hq_alt(self,value):
        path=self.root/BASE/"index.html"
        text,count=re.subn(r'(<img\b[^>]*class="[^"]*regi-hq-art[^"]*"[^>]*\balt=")[^"]*(")',lambda m:m.group(1)+value+m.group(2),path.read_text(),count=1)
        self.assertEqual(count,1)
        path.write_text(text)

    def review(self):
        return ux_review(self.root,self.fixture)

    def test_real_runtime_markup_and_catalogue(self):
        checks,details=self.review()
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(details["navigation_targets_count"],26)
        self.assertEqual(details["department_count"],42)
        self.assertEqual(details["native_mode_controls_count"],3)
        self.assertEqual(details["native_floor_controls_count"],8)
        for key in ["wcag_compliance_verified","browser_test_performed","physical_device_verified","publication_authorized"]:
            self.assertIs(details[key],False)

    def test_mutable_visual_text_does_not_break_semantic_checks(self):
        self.change_hq_alt("Imagen ilustrativa de la sede")
        checks,_=self.review()
        self.assertTrue(all(checks.values()),checks)

    def test_duplicate_navigation_and_target_ids_fail(self):
        self.edit("index.html",'data-view="inicio"','data-view="sede3d"')
        self.assertFalse(self.review()[0]["native_unique_navigation_buttons"])
        self.edit("index.html",'<section id="inicio"', '<section id="sede3d"')
        self.assertFalse(self.review()[0]["navigation_targets_unique_views"])

    def test_hidden_or_disabled_native_control_fails(self):
        self.edit("index.html",'id="regiHQArt"','id="regiHQArt" aria-hidden="true"')
        self.assertFalse(self.review()[0]["hq_native_mode_buttons_and_pressed_state"])
        self.edit("index.html",'data-regi-floor="overview"','data-regi-floor="overview" disabled')
        self.assertFalse(self.review()[0]["hq_native_floor_buttons_unique"])

    def test_alt_and_fallback_missing_fail(self):
        self.change_hq_alt("")
        self.assertFalse(self.review()[0]["static_hq_image_has_alt_and_local_asset"])
        (self.root/BASE/self.image_names[0][2:]).unlink()
        self.assertFalse(self.review()[0]["loader_fallback_source_markers_and_assets"])

    def test_catalogue_duplicate_and_directory_label_missing_fail(self):
        path=self.root/BASE/"regi-org-catalog-v1.json"
        data=json.loads(path.read_text())
        data["departments"][1]["id"]=data["departments"][0]["id"]
        path.write_text(json.dumps(data))
        self.assertFalse(self.review()[0]["catalogue_42_unique_id_and_names"])
        self.edit("regi-hq-directory.js",'select.setAttribute("aria-label","Departamento de la sede");','// select.setAttribute("aria-label","Departamento de la sede");\n')
        self.assertFalse(self.review()[0]["directory_native_select_and_catalogue_mapping_markers"])

    def test_fixture_cannot_be_runtime_evidence(self):
        original=copy.deepcopy(self.fixture)
        for changes in ({"fixture_only":False},{"status":"ready_for_owner_review"},{"publication_authorized":True},{"missing_checks":[]},{"missing_checks":[True,{}]},{"external_actions":False}):
            self.fixture={**original,**changes}
            self.assertFalse(self.review()[0]["fixture_017_remains_blocked_and_synthetic"])

if __name__=="__main__":
    unittest.main()
