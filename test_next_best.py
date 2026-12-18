import unittest
from diagnostic_engine import analyze


class NextBestTestTests(unittest.TestCase):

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
            "ports": {"WEB": {"port_state": "closed"}}
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn(
            "systemctl status apache2",
            issue["next_best_test"]
        )

    def test_filtered_port(self):
        self.results["SSH"]["ok"] = False
        advanced = {
            "ports": {"SSH": {"port_state": "filtered"}}
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("firewall", issue["next_best_test"])

    def test_dns_failure(self):
        self.results["DNS"]["ok"] = False
        advanced = {
            "dns_details": {"dns_status": "NXDOMAIN"}
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn("DNS zone", issue["next_best_test"])

    def test_network_failure(self):
        self.results["SSH_PING"]["ok"] = False
        self.results["SSH"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertIn("neighbor", issue["next_best_test"])

    def test_icmp_filtering(self):
        self.results["SSH_PING"]["ok"] = False
        issue = analyze(self.results)[0]
        self.assertIn("TCP", issue["next_best_test"])

    def test_application_failure(self):
        self.results["HTTP"]["ok"] = False
        advanced = {
            "ports": {"WEB": {"port_state": "open"}}
        }
        issue = analyze(self.results, advanced)[0]
        self.assertIn(
            "application logs", issue["next_best_test"]
        )


if __name__ == "__main__":
    unittest.main()
