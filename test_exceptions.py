import unittest
from unittest.mock import patch
from advanced_diagnostics import run_command
import cli

class ExceptionTests(unittest.TestCase):

    def test_missing_command(self):
        result = run_command(
            ["sna18_nonexistent_command"]
        )
        self.assertFalse(result["ok"])

    def test_command_timeout(self):
        result = run_command(
            ["sleep", "2"], timeout=1
        )
        self.assertFalse(result["ok"])

    def test_nonzero_exit_status(self):
        result = run_command(["false"])
        self.assertFalse(result["ok"])

    def test_successful_command(self):
        result = run_command(["echo", "SNA18"])
        self.assertTrue(result["ok"])
        self.assertIn("SNA18", result["evidence"])

    def test_cli_engine_exception(self):
        with patch(
            "cli.run_diagnostics",
            side_effect=RuntimeError("Controlled test")
        ):
            with patch(
                "sys.argv",
                ["cli.py", "--mode", "basic"]
            ):
                self.assertEqual(cli.main(), 2)

if __name__ == "__main__":
    unittest.main()
