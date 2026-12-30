import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import auth_triage as at


def syslog(n, msg, host="web01", pid=1000):
    return f"Dec 14 10:{n // 60:02d}:{n % 60:02d} {host} sshd[{pid}]: {msg}"


LOG = []
# 12 failures from one external address against several users, then nothing accepted.
for i, user in enumerate(["root", "admin", "test", "oracle", "ubuntu", "root"] * 2):
    LOG.append(syslog(i, f"Failed password for {'invalid user ' if user not in ('root',) else ''}{user} from 203.0.113.50 port {40000 + i} ssh2"))
# 3 failures then a password success from a second external address.
for i in range(3):
    LOG.append(syslog(100 + i, "Failed password for deploy from 198.51.100.7 port 5000 ssh2"))
LOG.append(syslog(110, "Accepted password for deploy from 198.51.100.7 port 5001 ssh2"))
# Clean key login from the office network.
LOG.append(syslog(200, "Accepted publickey for alice from 10.0.0.15 port 51234 ssh2: ED25519 SHA256:abc"))
# Invalid user line and unrelated sshd noise.
LOG.append(syslog(300, "Invalid user git from 192.0.2.9 port 6000"))
LOG.append(syslog(301, "Connection closed by 192.0.2.9 port 6000 [preauth]"))
LOG.append("Dec 14 10:59:59 web01 CRON[42]: pam_unix(cron:session): session opened for user root")
# journalctl short-iso format and the newer sshd-session process name.
LOG.append("2026-12-14T11:00:00+08:00 web01 sshd-session[77]: Failed publickey for bob from 2001:db8::5 port 22 ssh2")


class TriageTests(unittest.TestCase):
    def run_triage(self, *extra, lines=LOG):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "auth.log"
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                at.main([str(p), "--format", "json", *extra])
        rep = json.loads(buf.getvalue())
        return rep, {r["source"]: r for r in rep["rows"]}

    def test_brute_force_spray_and_root(self):
        _, rows = self.run_triage()
        r = rows["203.0.113.50"]
        self.assertEqual(r["failures"], 12)
        self.assertEqual(r["distinct_users_tried"], 5)
        self.assertEqual(r["root_attempts"], 4)
        self.assertEqual(r["scope"], "external")
        for flag in ("brute-force", "spray", "root-attempt"):
            self.assertIn(flag, r["flags"])

    def test_success_after_failure_is_ranked_first(self):
        rep, rows = self.run_triage()
        self.assertEqual(rep["rows"][0]["source"], "198.51.100.7")
        self.assertEqual(rep["needs_review_first"], ["198.51.100.7"])
        self.assertIn("password-login", rows["198.51.100.7"]["flags"])

    def test_key_login_from_internal_network_is_not_flagged(self):
        _, rows = self.run_triage()
        r = rows["10.0.0.15"]
        self.assertEqual(r["scope"], "internal")
        self.assertEqual(r["flags"], [])
        self.assertEqual(r["accepted_logins"][0]["method"], "publickey")

    def test_invalid_user_and_noise(self):
        rep, rows = self.run_triage()
        self.assertEqual(rows["192.0.2.9"]["invalid_user_attempts"], 1)
        self.assertEqual(rep["sshd_lines_not_recognised"], 1)

    def test_iso_timestamps_ipv6_and_sshd_session(self):
        _, rows = self.run_triage()
        r = rows["2001:db8::5"]
        self.assertEqual(r["failures"], 1)
        self.assertTrue(r["first_seen"].startswith("2026-12-14T11:00:00"))

    def test_threshold_is_configurable(self):
        _, rows = self.run_triage("--threshold", "3")
        self.assertIn("brute-force", rows["198.51.100.7"]["flags"])

    def test_masking(self):
        rep, rows = self.run_triage("--mask")
        self.assertIn("203.0.113.x", rows)
        self.assertIn("2001:db8::/48", rows)
        self.assertNotIn("203.0.113.50", json.dumps(rep))

    def test_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "auth.log"
            p.write_text("\n".join(LOG) + "\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                at.main([str(p)])
        text = buf.getvalue()
        self.assertIn("**Review first:**", text)
        self.assertIn("Nothing was blocked or changed", text)


if __name__ == "__main__":
    unittest.main()
