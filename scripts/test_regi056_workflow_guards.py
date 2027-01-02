"""Offline inspection plus event/ref truth table for the exact accepted guards."""
from pathlib import Path
import unittest
from regi054_workflow_review import inspect,mapping_sections,main_guard,workflow_review
from regi_internal_executor import ROOT

FILES={
    "deploy-regi-worker.yml":("deploy",False),
    "deploy-regi-mcp.yml":("deploy",False),
    "regi-nightly-research.yml":("research",False),
    "regi-safe-public-source-research.yml":("background-work",True),
}

def inspect_job(name,job):
    text=(ROOT/".github/workflows"/name).read_text()
    root=mapping_sections(list(enumerate(text.splitlines(),1)),0)
    return text,mapping_sections(mapping_sections(root["jobs"]["children"],2)[job]["children"],4)

def evaluate_exact_guard(expression, event, ref):
    # No eval, and no claim of implementing arbitrary Actions expressions.
    guards={"github.ref == 'refs/heads/main'":lambda:ref=="refs/heads/main",
            "github.ref == 'refs/heads/main' && github.event_name != 'pull_request'":
                 lambda:ref=="refs/heads/main" and event!="pull_request"}
    if expression not in guards:raise ValueError("unapproved_expression")
    return guards[expression]()

class ScopeGuardsTests(unittest.TestCase):
    def test_four_real_jobs_truth_table_and_no_review_findings(self):
        for name,(job,exclude_pr) in FILES.items():
            text,sections=inspect_job(name,job)
            expression=sections["if"]["value"]
            expected="github.ref == 'refs/heads/main'"+(" && github.event_name != 'pull_request'" if exclude_pr else "")
            self.assertEqual(expression,expected)
            self.assertTrue(main_guard(sections))
            self.assertFalse(inspect(name,text)["findings"],name)
            for event in ("push","workflow_dispatch","schedule","pull_request"):
                for ref in ("refs/heads/main","refs/heads/work/nexo/REGI-056","refs/heads/main-other","refs/tags/main","refs/pull/42/merge"):
                    with self.subTest(name=name,event=event,ref=ref):
                        # Test job condition alone; trigger declarations are tested independently.
                        self.assertEqual(evaluate_exact_guard(expression,event,ref),
                                         ref=="refs/heads/main" and (not exclude_pr or event!="pull_request"))

    def test_production_deploy_triggers_remain_main_push_and_manual_not_pr(self):
        for name in ("deploy-regi-worker.yml","deploy-regi-mcp.yml"):
            text,_=inspect_job(name,"deploy")
            info=inspect(name,text)
            self.assertEqual(info["events"],["push","workflow_dispatch"])
            self.assertEqual(info["push_branches"],["main"])
            self.assertEqual(info["deployment_reference_jobs"],1)
            self.assertEqual(info["secret_reference_jobs"],1)

    def test_pr_test_job_and_supervised_background_condition_preserved(self):
        name="regi-safe-public-source-research.yml"
        text,pr=inspect_job(name,"internal-executor-pr-tests")
        self.assertEqual(pr["if"]["value"],"github.event_name == 'pull_request'")
        self.assertEqual(inspect(name,text)["events"],["pull_request","push","schedule","workflow_dispatch"])
        self.assertEqual(inspect(name,text)["push_branches"],["main"])

    def test_missing_or_weakened_guard_is_detected(self):
        for name,job in (("deploy-regi-worker.yml","deploy"),("deploy-regi-mcp.yml","deploy"),
                         ("regi-safe-public-source-research.yml","background-work")):
            text,sections=inspect_job(name,job)
            guard=sections["if"]["value"]
            for replacement in ("", "    if: github.ref == 'refs/heads/main' || always()\n",
                                "    if: startsWith(github.ref, 'refs/heads/main')\n"):
                altered=text.replace("    if: "+guard+"\n",replacement,1)
                findings=inspect(name,altered)["findings"]
                self.assertIn("sensitive_manual_dispatch_not_main_guarded",{row["code"] for row in findings})
        with self.assertRaises(ValueError):
            evaluate_exact_guard("github.ref == 'refs/heads/main' || always()","workflow_dispatch","refs/heads/other")

    def test_current_workflow_scan_is_clean_without_silencing_checks(self):
        checks,details=workflow_review(ROOT)
        self.assertTrue(all(checks.values()),details["findings"])
        self.assertEqual(details["findings_count"],0)
        self.assertFalse(details["workflow_execution_authorized"])
        self.assertFalse(details["production_verified"])
        self.assertFalse(details["live_account_permissions_verified"])
        self.assertFalse(details["quota_verified"])

if __name__=="__main__":
    unittest.main()
