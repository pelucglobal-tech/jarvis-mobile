import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_task_coordinator import validate

def base():
 return {"schemaVersion":1,"budgetEUR":0,"tasks":[
  {"taskId":"t1","departmentId":"D01","action":"internal_prepare","dependsOn":[]},
  {"taskId":"t2","departmentId":"D04","action":"internal_prepare","dependsOn":["t1"]}]}
class TaskCoordinatorTests(unittest.TestCase):
 def test_internal_tasks_routed_for_owner_review(self):
  r=validate(base()); self.assertEqual(r["summary"]["tasks_ready_for_internal_queue"],2)
  self.assertEqual(r["summary"]["plan_status"],"owner_review_required")
 def test_publication_is_blocked(self):
  d=base(); d["tasks"][0]["action"]="publish"
  self.assertEqual(validate(d)["tasks"][0]["status"],"blocked_owner_approval")
 def test_spending_is_blocked(self):
  d=base(); d["tasks"][0]["action"]="spend"
  self.assertEqual(validate(d)["summary"]["tasks_blocked"],1)
 def test_invalid_department_rejected(self):
  d=base(); d["tasks"][0]["departmentId"]="D99"
  with self.assertRaisesRegex(ValueError,"task_department_invalid"): validate(d)
 def test_duplicate_task_ids_rejected(self):
  d=base(); d["tasks"][1]["taskId"]="t1"
  with self.assertRaisesRegex(ValueError,"task_id_invalid_or_duplicate"): validate(d)
 def test_missing_dependency_blocks(self):
  d=base(); d["tasks"][1]["dependsOn"]=["missing"]
  self.assertEqual(validate(d)["tasks"][1]["status"],"blocked_missing_dependency")
 def test_dependency_cycle_rejected(self):
  d=base(); d["tasks"][0]["dependsOn"]=["t2"]
  with self.assertRaisesRegex(ValueError,"task_dependency_cycle"): validate(d)
 def test_nonzero_budget_rejected(self):
  d=base(); d["budgetEUR"]=2
  with self.assertRaisesRegex(ValueError,"budget_must_be_zero"): validate(d)
if __name__=="__main__": unittest.main()
