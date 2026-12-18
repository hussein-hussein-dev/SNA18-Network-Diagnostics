import unittest
from diagnostic_engine import analyze


class CorrelationTests(unittest.TestCase):

    def setUp(self):
        self.results = {
            key: {"ok": True, "evidence": "Test"}
            for key in [
                "WEB_PING", "DNS_PING", "SSH_PING",
                "HTTP", "DNS", "SSH"
            ]
        }

    def test_closed_port(self):
        self.results["HTTP"]["ok"] = False
        advanced = {
            "ports": {
                "WEB": {"port_state": "closed"}
            }
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("stopped service", issue["cause"])

    def test_filtered_port(self):
        self.results["SSH"]["ok"] = False
        advanced = {
            "ports": {
                "SSH": {"port_state": "filtered"}
            }
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("filtering", issue["cause"])

    def test_open_port_failure(self):
        self.results["HTTP"]["ok"] = False
        advanced = {
            "ports": {
                "WEB": {"port_state": "open"}
            }
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("application-level", issue["cause"])

    def test_dns_nxdomain(self):
        self.results["DNS"]["ok"] = False
        advanced = {
            "dns_details": {
                "dns_status": "NXDOMAIN"
            }
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("NXDOMAIN", issue["cause"])

    def test_dns_wrong_address(self):
        self.results["DNS"]["ok"] = False
        advanced = {
            "dns_details": {
                "dns_status": "NOERROR",
                "resolution_ok": False
            }
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("unexpected DNS", issue["cause"])

    def test_partial_packet_loss(self):
        advanced = {
            "latency": {
                "SSH": {
                    "packet_loss": 33.3,
                    "average_latency": 5
                }
            }
        }
        issues = analyze(self.results, advanced)
        self.assertEqual(
            issues[0]["category"], "PACKET_LOSS"
        )


if __name__ == "__main__":
    unittest.main()
