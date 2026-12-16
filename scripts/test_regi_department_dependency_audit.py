import unittest
from scripts.regi_department_dependency_audit import audit_dependencies

class DepartmentDependencyAuditTests(unittest.TestCase):
    def test_orders_explicit_acyclic_dependencies(self):
        r=audit_dependencies({"nodes":[{"id":"D01","state":"ready"},{"id":"D02","state":"pending"},{"id":"D03","state":"ready"}],"dependencies":[{"depends_on":"D01","blocks":"D02"},{"depends_on":"D02","blocks":"D03"}]})
        self.assertTrue(r["valid"]); self.assertEqual(r["topological_order"],["D01","D02","D03"]); self.assertEqual(r["inferred_dependencies"],0)
    def test_reports_blocker_without_mutating_node_state(self):
        r=audit_dependencies({"nodes":[{"id":"A","state":"blocked"},{"id":"B","state":"pending"}],"dependencies":[{"depends_on":"A","blocks":"B"}]})
        b=next(x for x in r["nodes"] if x["id"]=="B"); self.assertEqual(b["blocked_by"],["A"]); self.assertEqual(b["state"],"pending")
    def test_detects_cycle(self):
        r=audit_dependencies({"nodes":[{"id":"A"},{"id":"B"}],"dependencies":[{"depends_on":"A","blocks":"B"},{"depends_on":"B","blocks":"A"}]})
        self.assertFalse(r["valid"]); self.assertIn("dependency_cycle_detected",r["blockers"])
    def test_rejects_missing_endpoint(self):
        r=audit_dependencies({"nodes":[{"id":"A"}],"dependencies":[{"depends_on":"X","blocks":"A"}]})
        self.assertIn("dependency_endpoint_missing",r["blockers"])
    def test_rejects_self_dependency(self):
        r=audit_dependencies({"nodes":[{"id":"A"}],"dependencies":[{"depends_on":"A","blocks":"A"}]})
        self.assertIn("self_dependency",r["blockers"])
    def test_duplicate_node_id(self):
        r=audit_dependencies({"nodes":[{"id":"A"},{"id":"A"}],"dependencies":[]})
        self.assertIn("duplicate_node_id",r["blockers"])
    def test_duplicate_edge_is_warning(self):
        r=audit_dependencies({"nodes":[{"id":"A"},{"id":"B"}],"dependencies":[{"depends_on":"A","blocks":"B"},{"depends_on":"A","blocks":"B"}]})
        self.assertTrue(r["valid"]); self.assertIn("duplicate_dependency",r["warnings"])
    def test_invalid_input_fails_closed(self):
        r=audit_dependencies(None); self.assertFalse(r["valid"]); self.assertIn("graph_invalid",r["blockers"])
    def test_no_assignments_or_external_actions(self):
        r=audit_dependencies({"nodes":[{"id":"A","state":"ready"}],"dependencies":[]})
        self.assertEqual(r["assignments_created"],0); self.assertEqual(r["external_actions"],0); self.assertEqual(r["spending_eur"],0)

if __name__ == "__main__": unittest.main()
