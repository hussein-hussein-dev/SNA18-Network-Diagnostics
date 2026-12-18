import unittest
from diagnostic_engine import analyze
from test_selector import rank_tests


class AdaptiveTests(unittest.TestCase):

    def get_issue(self, state):
        results = {
            key: {"ok": True, "evidence": "Test"}
            for key in [
                "WEB_PING", "DNS_PING", "SSH_PING",
                "HTTP", "DNS", "SSH"
            ]
        }

        results["HTTP"]["ok"] = False

        advanced = {
            "ports": {
                "WEB": {"port_state": state}
            }
        }

        return analyze(results, advanced)[0]

    def test_open_port(self):
        issue = self.get_issue("open")
        self.assertNotIn(
            "Stopped service",
            issue["remaining_causes"]
        )
        self.assertEqual(
            issue["recommended_test"]["score"], 0.5
        )

    def test_closed_port(self):
        issue = self.get_issue("closed")
        self.assertEqual(
            issue["recommended_test"]["test"],
            "Check service status"
        )

    def test_unknown_port(self):
        issue = self.get_issue("unknown")
        self.assertIsNone(issue["remaining_causes"])

    def test_completed_test_excluded(self):
        ranked = rank_tests(
            "SERVICE",
            completed_tests=["Check service status"]
        )
        self.assertNotIn(
            "Check service status",
            [test["test"] for test in ranked]
        )

    def test_single_remaining_cause(self):
        self.assertEqual(
            rank_tests(
                "SERVICE",
                remaining_causes=["Stopped service"]
            ),
            []
        )


if __name__ == "__main__":
    unittest.main()
