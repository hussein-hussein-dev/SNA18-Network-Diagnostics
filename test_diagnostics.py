import unittest
from diagnostics import run_diagnostics

class DiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run_diagnostics()

    def test_results(self):
        self.assertIn("results", self.report)

    def test_six_checks(self):
        self.assertEqual(len(self.report["results"]), 6)

    def test_duration(self):
        self.assertGreater(self.report["duration"], 0)

    def test_healthy_network(self):
        for result in self.report["results"].values():
            self.assertTrue(result["ok"])

if __name__ == "__main__":
    unittest.main()
