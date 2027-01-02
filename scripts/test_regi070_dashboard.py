from __future__ import annotations
from copy import deepcopy
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stderr
import io
import sys
import regi070_dashboard as d


class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags=[];self.ids=[];self.urls=[];self.events=[]
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for k,v in attrs:
            if k=="id":self.ids.append(v)
            if k in ("src","href","action","poster"):self.urls.append(v)
            if k.startswith("on"):self.events.append(k)


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture=json.loads(Path(__file__).with_name("regi070_fixture.json").read_text())
        cls.hashes={k:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for k,v in cls.fixture.items()}

    def fresh(self):
        return deepcopy(self.fixture)

    def rejected(self,data):
        with self.assertRaises((d.InvalidReport,KeyError,TypeError)):
            d.render(data,self.hashes)

    def test_exact_department_ids_and_accessible_sections(self):
        page=d.render(self.fixture,self.hashes); s=Scan();s.feed(page)
        self.assertEqual(set(x for x in s.ids if d.DEPT.fullmatch(x)),{f"D{i:02}" for i in range(1,43)})
        self.assertEqual(len(s.ids),len(set(s.ids)))
        self.assertTrue({"hechos","propuestas","bloqueos","actividad","departamentos","evidencia"}<=set(s.ids))
        self.assertIn('lang="es"',page);self.assertIn("Saltar a resultados",page)
        self.assertIn('scope="col"',page);self.assertIn("<caption>",page)

    def test_offline_csp_and_no_script_or_remote(self):
        page=d.render(self.fixture,self.hashes);s=Scan();s.feed(page)
        self.assertNotIn("script",s.tags);self.assertNotIn("iframe",s.tags)
        self.assertNotIn("form",s.tags);self.assertFalse(s.events)
        self.assertTrue(all(v.startswith("#") for v in s.urls))
        self.assertIn("connect-src 'none'",page);self.assertIn("default-src 'none'",page)

    def test_real_activity_never_inferred(self):
        page=d.render(self.fixture,self.hashes)
        self.assertIn("No hay telemetría",page)
        self.assertIn("no demuestra inactividad global",page)
        self.assertIn("no atribución de tareas ni actividad al departamento",page)
        self.assertNotIn("agentes trabajando",page)

    def test_actual_metrics_and_blocked_rows(self):
        page=d.render(self.fixture,self.hashes)
        self.assertIn(">45<",page);self.assertIn("Tareas bloqueadas",page)
        self.assertIn("LOOP_A",page);self.assertIn("Aplazadas por capacidad",page)
        self.assertIn("Cumple criterio",page);self.assertIn("No cumple criterio",page)

    def test_d13_excluded(self):
        page=d.render(self.fixture,self.hashes)
        segment=page.split('id="D13"',1)[1].split('</article>',1)[0]
        self.assertIn("Área excluida",segment)
        self.assertIn("sin propuestas",segment)

    def test_unrelated_department_no_fabricated_data(self):
        page=d.render(self.fixture,self.hashes)
        segment=page.split('id="D02"',1)[1].split('</article>',1)[0]
        self.assertIn("Sin resultados de departamento explícitamente atribuidos",segment)
        self.assertIn("sin telemetría",segment)

    def test_regi061_reference_and_action_separate(self):
        page=d.render(self.fixture,self.hashes)
        segment=page.split('id="D31"',1)[1].split('</article>',1)[0]
        self.assertIn("Referencia curada",segment);self.assertIn("Propuesta de acción",segment)
        self.assertIn("MDN Web Docs",segment)

    def test_source_hashes_visible_and_deterministic(self):
        a=d.render(self.fixture,self.hashes)
        self.assertEqual(a,d.render(self.fixture,self.hashes))
        for sha in self.hashes.values(): self.assertIn(sha,a)

    def test_input_not_mutated(self):
        data=self.fresh();before=deepcopy(data)
        d.render(data,self.hashes)
        self.assertEqual(data,before)

    def test_xss_strings_are_escaped(self):
        data=self.fresh()
        payload='<img src=x onerror=alert(1)>'
        data["catalog"]["departments"][0]["name"]=payload
        data["knowledge"]["results"][0]["claim"]=payload
        page=d.render(data,self.hashes);s=Scan();s.feed(page)
        self.assertNotIn(payload,page);self.assertIn("&lt;img",page)
        self.assertNotIn("img",s.tags);self.assertFalse(s.events)

    def test_incomplete_catalog(self):
        data=self.fresh();data["catalog"]["departments"].pop();self.rejected(data)

    def test_duplicate_catalog(self):
        data=self.fresh();data["catalog"]["departments"][1]["id"]="D01";self.rejected(data)

    def test_unexpected_source_type(self):
        data=self.fresh();data["queue"]["kind"]="LIVE";self.rejected(data)

    def test_false_execution_is_not_number(self):
        data=self.fresh();data["queue"]["actions_executed"]=False;self.rejected(data)

    def test_nonzero_execution_is_rejected(self):
        for source,key in [("queue","reservations_made"),("capacity","executed_units"),("experiments","real_actions"),("interop","real_actions")]:
            with self.subTest(source=source):
                data=self.fresh();data[source][key]=1;self.rejected(data)

    def test_external_knowledge_authorization_is_rejected(self):
        data=self.fresh();data["knowledge"]["results"][0]["execution_authorized"]=True;self.rejected(data)

    def test_expired_is_only_reference(self):
        data=self.fresh();data["knowledge"]["results"][0]["freshness"]="expired_reference_only"
        page=d.render(data,self.hashes);self.assertIn("expired_reference_only",page)

    def test_knowledge_count_mismatch(self):
        data=self.fresh();data["knowledge"]["returned_count"]=5;self.rejected(data)

    def test_knowledge_D13_mapping_rejected(self):
        data=self.fresh();data["knowledge"]["results"][0]["department_ids"]=["D13"];self.rejected(data)

    def test_inconsistent_queue_counts(self):
        data=self.fresh();data["queue"]["counts"]["blocked"]=0;self.rejected(data)

    def test_blocked_task_cannot_be_proposed(self):
        data=self.fresh();data["queue"]["proposed_order"]=["EXTERNAL"];self.rejected(data)

    def test_capacity_cannot_exclude_and_plan(self):
        data=self.fresh();j=next(x for x in data["capacity"]["jobs"] if x["planned_units"]>0)
        j["exclusion"]="cost_unknown";self.rejected(data)

    def test_capacity_total_mismatch(self):
        data=self.fresh();data["capacity"]["planned_units"]=0;self.rejected(data)

    def test_inventory_approval_not_accepted(self):
        data=self.fresh();data["inventory"]["approval"]="APROBADA";self.rejected(data)

    def test_inventory_counts_recomputed(self):
        data=self.fresh();data["inventory"]["physical_counts"]["COINCIDE"]=0;self.rejected(data)

    def test_other_inventory_valid_status_is_shown(self):
        data=self.fresh();r=data["inventory"]["rows"][0]
        data["inventory"]["physical_counts"][r["physical_status"]]-=1
        r["physical_status"]="RUTA_NO_SEGURA";data["inventory"]["physical_counts"]["RUTA_NO_SEGURA"]=1
        page=d.render(data,self.hashes);self.assertIn("RUTA_NO_SEGURA",page)

    def test_experiment_criterion_recomputed(self):
        data=self.fresh();data["experiments"]["results"][0]["criterion_met"]=False;self.rejected(data)

    def test_experiment_autoapply_rejected(self):
        data=self.fresh();data["experiments"]["auto_applied"]=True;self.rejected(data)

    def test_interop_commits_require_exact_keys(self):
        data=self.fresh();data["interop"]["source_commits"].pop("061");self.rejected(data)

    def integrated(self):
        data=self.fresh()
        direct=data["knowledge"]
        data["knowledge"]={"automatic_application":False,"source_corpus":"REGI-033","queries":[direct]}
        data["inventory"]=deepcopy(data["interop"]["clean_inventory"])
        hashes={k:hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest() for k,v in data.items()}
        data["status"]={"approval":"NO_EVALUADA","artifact_matches":5,"automatic_application":False,
                        "classification":"OFFLINE_CLI_RESULTS_NOT_REAL_ACTIONS","complete":True,
                        "executed_units":0,"experiments":len(data["experiments"]["results"]),
                        "index_sha256":hashes["inventory"],"matches":[direct["match_count"]],
                        "planned_units":data["capacity"]["planned_units"],"proposed_order":data["queue"]["proposed_order"],
                        "queries":1,"quota_verified":False,"reservations_made":0}
        hashes["status"]=hashlib.sha256(json.dumps(data["status"],sort_keys=True).encode()).hexdigest()
        return data,hashes

    def test_integrated_status_consistent(self):
        data,hashes=self.integrated()
        page=d.render(data,hashes)
        self.assertIn("REGI-069: estado consistente",page)
        self.assertIn(hashes["status"],page)

    def test_integrated_status_wrong_index(self):
        data,hashes=self.integrated();data["status"]["index_sha256"]="0"*64
        with self.assertRaises(d.InvalidReport):d.render(data,hashes)

    def test_integrated_status_wrong_match_counts(self):
        data,hashes=self.integrated();data["status"]["matches"]=[99]
        with self.assertRaises(d.InvalidReport):d.render(data,hashes)

    def test_integrated_corpus_inconsistent(self):
        data,hashes=self.integrated()
        another=deepcopy(data["knowledge"]["queries"][0]);another["loaded_card_count"]+=1
        data["knowledge"]["queries"].append(another)
        with self.assertRaises(d.InvalidReport):d.render(data,hashes)

    def test_input_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"in.json";p.write_text('{"x":1,"x":2}')
            with self.assertRaises(d.InvalidReport):d.read_report(p)

    def test_input_size_and_symlink(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"in.json";p.write_bytes(b" "* (d.MAX_BYTES+1))
            with self.assertRaises(d.InvalidReport):d.read_report(p)
            p.write_text("{}")
            link=Path(root)/"alias";link.symlink_to(p)
            with self.assertRaises(d.InvalidReport):d.read_report(link)

    def test_input_nan_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"in.json";p.write_text('{"x":NaN}')
            with self.assertRaises(d.InvalidReport):d.read_report(p)

    def test_cli_build_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            argv=[];p=Path(root)
            for k,v in self.fixture.items():
                target=p/f"{k}.json";target.write_text(json.dumps(v),encoding="utf-8")
                argv+=["--"+k,str(target)]
            output=p/"out.html";argv+=["--output",str(output)]
            self.assertEqual(d.main(argv),0)
            a=output.read_bytes()
            with redirect_stderr(io.StringIO()):
                self.assertEqual(d.main(argv),2)
            self.assertEqual(a,output.read_bytes())

    def test_cli_invalid_input_has_no_output(self):
        with tempfile.TemporaryDirectory() as root:
            argv=[];p=Path(root)
            data=self.fresh();data["queue"]["actions_executed"]=3
            for k,v in data.items():
                target=p/f"{k}.json";target.write_text(json.dumps(v),encoding="utf-8")
                argv+=["--"+k,str(target)]
            output=p/"out.html";argv+=["--output",str(output)]
            with redirect_stderr(io.StringIO()):
                self.assertEqual(d.main(argv),2)
            self.assertFalse(output.exists())

if __name__=="__main__":
    unittest.main()
