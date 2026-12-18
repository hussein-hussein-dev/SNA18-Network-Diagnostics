import unittest
from diagnostic_engine import analyze


class EngineTests(unittest.TestCase):

    def setUp(self):
        self.results = {
            key: {"ok": True, "evidence": "Test"}
            for key in [
                "WEB_PING", "DNS_PING", "SSH_PING",
                "HTTP", "DNS", "SSH"
            ]
        }

    def test_healthy(self):
        self.assertEqual(analyze(self.results), [])

    def test_http_failure(self):
        self.results["HTTP"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertEqual(issue["server"], "WEB")
        self.assertEqual(issue["category"], "SERVICE")

    def test_dns_failure(self):
        self.results["DNS"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertEqual(issue["server"], "DNS")
        self.assertEqual(issue["category"], "SERVICE")

    def test_ssh_failure(self):
        self.results["SSH"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertEqual(issue["server"], "SSH")
        self.assertEqual(issue["category"], "SERVICE")

    def test_network_failure(self):
        self.results["SSH_PING"]["ok"] = False
        self.results["SSH"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertEqual(issue["category"], "CONNECTIVITY")
        self.assertEqual(issue["severity"], "CRITICAL")

    def test_icmp_filtering(self):
        self.results["SSH_PING"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertEqual(issue["category"], "ICMP")

    def test_high_latency(self):
        advanced = {
            "latency": {
                "SSH": {
                    "packet_loss": 0,
                    "average_latency": 100
                }
            }
        }
        issues = analyze(self.results, advanced)
        self.assertTrue(
            any(i["category"] == "LATENCY" for i in issues)
        )


if __name__ == "__main__":
    unittest.main()
