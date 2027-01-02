import tempfile
import unittest
from pathlib import Path
from regi054_workflow_review import inspect,workflow_review,WORKFLOWS
from regi_internal_executor import ROOT

def workflow(trigger="  push:\n    branches: [main]\n  workflow_dispatch:\n",guard="",permission="contents: read",step=None):
    if step is None:step="""      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: cloudflare/wrangler-action@v3
        with:
          apiToken: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          command: deploy
"""
    return "name: Fixture\non:\n"+trigger+"permissions:\n  "+permission+"\njobs:\n  test:\n"+guard+"    runs-on: ubuntu-latest\n    steps:\n"+step

class WorkflowScopeTests(unittest.TestCase):
    def codes(self,text):
        return {f["code"] for f in inspect("fixture.yml",text)["findings"]}

    def test_real_repository_sources_are_not_synthetic(self):
        checks,details=workflow_review(ROOT)
        total=len(list((ROOT/WORKFLOWS).glob("*.yml")))+len(list((ROOT/WORKFLOWS).glob("*.yaml")))
        self.assertEqual(details["workflows_checked"],total)
        self.assertGreater(details["jobs_checked"],40)
        self.assertGreaterEqual(details["candidate_jobs_checked"],10)
        self.assertFalse(details["workflow_execution_authorized"])
        self.assertFalse(details["production_verified"])
        self.assertFalse(details["quota_verified"])
        self.assertEqual(all(checks.values()),details["findings_count"]==0)

    def test_manual_dispatch_needs_main_job_guard_even_with_main_push(self):
        self.assertIn("sensitive_manual_dispatch_not_main_guarded",self.codes(workflow()))
        self.assertNotIn("sensitive_manual_dispatch_not_main_guarded",self.codes(workflow(guard="    if: github.ref == 'refs/heads/main'\n")))
        self.assertIn("sensitive_manual_dispatch_not_main_guarded",self.codes(workflow(guard="    if: github.ref == 'refs/heads/main' || always()\n")))

    def test_candidate_branch_secret_deploy_ref_blocked(self):
        codes=self.codes(workflow(trigger='  push:\n    branches: ["work/nexo/REGI-999"]\n'))
        self.assertIn("candidate_job_has_sensitive_or_production_reference",codes)
        self.assertIn("sensitive_push_not_main_only",codes)

    def test_pull_request_main_filter_is_not_main_ref(self):
        codes=self.codes(workflow(trigger="  pull_request:\n    branches: [main]\n"))
        self.assertIn("sensitive_job_not_excluded_from_pr",codes)

    def test_write_permissions_and_checkout_override(self):
        self.assertIn("workflow_permissions_not_explicit_read_only",self.codes(workflow(permission="contents: write")))
        self.assertIn("sensitive_checkout_ref_override_unreviewed",self.codes(workflow(step="""      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.inputs.ref }}
      - run: echo "${{ secrets.EXAMPLE }}"
""")))

    def test_two_candidate_checkouts_each_need_token_disabled(self):
        text=workflow(trigger='  push:\n    branches: ["work/nexo/REGI-999"]\n',step="""      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - uses: actions/checkout@v4
""")
        self.assertIn("candidate_checkout_credentials_not_disabled",self.codes(text))

    def test_declared_live_inference_even_on_main_needs_review(self):
        text=workflow(guard="    if: github.ref == 'refs/heads/main'\n",step="""      - run: curl -X POST "https://example.workers.dev/api/ai/chat"
""")
        self.assertIn("declared_live_inference_post_requires_owner_review",self.codes(text))

    def test_dry_run_not_misclassified_as_deploy(self):
        text=workflow(trigger='  pull_request:\n    branches: [main]\n',step="""      - run: npx --yes wrangler@4.173.1 deploy --dry-run --config wrangler-mcp.toml
""")
        self.assertEqual(inspect("fixture.yml",text)["deployment_reference_jobs"],0)
        self.assertFalse(self.codes(text))

    def test_unsupported_trigger_and_duplicate_key_fail_closed(self):
        for text in [workflow(trigger="  pull_request_target:\n    branches: [main]\n"),workflow()+"permissions:\n  contents: read\n"]:
            with self.assertRaises(ValueError):inspect("fixture.yml",text)

    def test_symlink_workflow_unreviewable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/WORKFLOWS).mkdir(parents=True)
            (root/WORKFLOWS/"fixture.yml").symlink_to(ROOT/WORKFLOWS/"deploy-regi-worker.yml")
            checks,details=workflow_review(root)
            self.assertFalse(checks["all_workflows_read_and_parsed_scoped_syntax"])
            self.assertEqual(details["scope_status"],"blocked_pending_workflow_review")

if __name__=="__main__":
    unittest.main()
