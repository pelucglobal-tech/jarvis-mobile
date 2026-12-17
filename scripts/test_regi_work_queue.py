import csv
import tempfile
import unittest
from pathlib import Path

from scripts.regi_work_queue import build_queue, schedule


class WorkQueueTests(unittest.TestCase):
    def test_groups_independent_tasks_and_orders_dependencies(self):
        rows = schedule([
            {"id": "a", "tarea": "Investigar", "depende_de": ""},
            {"id": "b", "tarea": "Diseñar", "depende_de": ""},
            {"id": "c", "tarea": "Revisar", "depende_de": "a;b"},
            {"id": "d", "tarea": "Empaquetar", "depende_de": "c"},
        ])
        self.assertEqual([r["id"] for r in rows], ["a", "b", "c", "d"])
        self.assertEqual(rows[0]["bloque_paralelo"], rows[1]["bloque_paralelo"])
        self.assertLess(rows[1]["bloque_paralelo"], rows[2]["bloque_paralelo"])
        self.assertLess(rows[2]["bloque_paralelo"], rows[3]["bloque_paralelo"])
        self.assertTrue(all(r["estado"] == "pendiente_revision_propietario" for r in rows))

    def test_rejects_unknown_dependency(self):
        with self.assertRaises(ValueError):
            schedule([{"id": "a", "tarea": "A", "depende_de": "missing"}])

    def test_rejects_dependency_cycle(self):
        with self.assertRaises(ValueError):
            schedule([
                {"id": "a", "tarea": "A", "depende_de": "b"},
                {"id": "b", "tarea": "B", "depende_de": "a"},
            ])

    def test_rejects_duplicate_ids_and_self_dependency(self):
        with self.assertRaises(ValueError):
            schedule([{"id": "a", "tarea": "A", "depende_de": ""},
                      {"id": "a", "tarea": "Other", "depende_de": ""}])
        with self.assertRaises(ValueError):
            schedule([{"id": "a", "tarea": "A", "depende_de": "a"}])

    def test_csv_builder_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "in.csv", root / "out.csv"
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["id", "tarea", "depende_de"])
                writer.writeheader()
                writer.writerow({"id": "a", "tarea": "A", "depende_de": ""})
            self.assertEqual(len(build_queue(source, output)), 1)
            with self.assertRaises(ValueError):
                build_queue(source, output)


if __name__ == "__main__":
    unittest.main()
