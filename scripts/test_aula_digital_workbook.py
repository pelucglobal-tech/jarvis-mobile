import unittest
from pathlib import Path

WORKBOOK = Path("products/aula-digital/kit-practico-ia-v1/CUADERNO_PRACTICO_7_DIAS.md")


class WorkbookContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = WORKBOOK.read_text(encoding="utf-8")

    def test_contains_seven_distinct_learning_days(self):
        for day in range(1, 8):
            self.assertIn(f"## Día {day} —", self.content)

    def test_each_day_has_a_practical_activity(self):
        sections = self.content.split("## Día ")[1:8]
        self.assertEqual(len(sections), 7)
        for section in sections:
            self.assertIn("**Práctica:**", section)

    def test_privacy_and_verification_are_explicit(self):
        self.assertIn("no introduzcas contraseñas", self.content.lower())
        self.assertIn("verificar antes de confiar", self.content.lower())
        self.assertIn("no inventes fuentes", self.content.lower())

    def test_no_guaranteed_income_or_results_claim(self):
        self.assertIn("no garantiza ahorro de tiempo, ingresos", self.content.lower())
        self.assertIn("no publicado ni puesto a la venta", self.content.lower())

    def test_has_final_reusable_template_and_self_assessment(self):
        self.assertIn("mi plantilla final", self.content.lower())
        self.assertIn("evaluación final", self.content.lower())


if __name__ == "__main__":
    unittest.main()
