import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import sshd_audit as sa

RAW_WEAK = """\
# example
Port 22
PermitRootLogin yes
PasswordAuthentication yes
PermitEmptyPasswords yes
X11Forwarding yes
MaxAuthTries 10
LoginGraceTime 2m
Ciphers aes256-ctr,aes128-cbc,3des-cbc
MACs hmac-sha2-256,hmac-md5
KexAlgorithms curve25519-sha256,diffie-hellman-group1-sha1
Include /etc/ssh/sshd_config.d/*.conf
Match User backup
    PasswordAuthentication no
"""

RAW_GOOD = """\
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
AllowGroups ssh-users
MaxAuthTries 3
LoginGraceTime 30
AllowTcpForwarding no
ClientAliveInterval 300
"""


def effective(**overrides):
    base = {f"key{i}": "x" for i in range(30)}
    base.update({"permitrootlogin": "no", "passwordauthentication": "no", "kbdinteractiveauthentication": "no",
                 "pubkeyauthentication": "yes", "maxauthtries": "3", "logingracetime": "30",
                 "allowtcpforwarding": "no", "clientaliveinterval": "300", "allowgroups": "ssh-users"})
    base.update(overrides)
    return "\n".join(f"{k} {v}" for k, v in base.items()) + "\n"


class AuditTests(unittest.TestCase):
    def run_audit(self, text, *extra):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cfg"
            p.write_text(text, encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = sa.main([str(p), "--format", "json", *extra])
            return code, json.loads(buf.getvalue())

    def by_key(self, report):
        return {f["keyword"]: f for f in report["findings"]}

    def test_weak_raw_config(self):
        code, rep = self.run_audit(RAW_WEAK)
        f = self.by_key(rep)
        self.assertEqual(code, 1)
        self.assertFalse(rep["effective_config"])
        self.assertEqual(f["PermitRootLogin"]["severity"], "high")
        self.assertEqual(f["PasswordAuthentication"]["severity"], "high")  # because root login is also yes
        self.assertEqual(f["PermitEmptyPasswords"]["severity"], "high")
        self.assertEqual(f["X11Forwarding"]["severity"], "low")
        self.assertEqual(f["MaxAuthTries"]["value"], "10")
        self.assertEqual(f["LoginGraceTime"]["value"], "2m")
        self.assertIn("aes128-cbc", f["ciphers"]["value"])
        self.assertIn("3des-cbc", f["ciphers"]["value"])
        self.assertNotIn("aes256-ctr", f["ciphers"]["value"])
        self.assertEqual(f["macs"]["value"], "hmac-md5")
        self.assertEqual(f["kexalgorithms"]["value"], "diffie-hellman-group1-sha1")

    def test_match_block_not_applied_globally_and_reported(self):
        _, rep = self.run_audit(RAW_WEAK)
        self.assertEqual(self.by_key(rep)["PasswordAuthentication"]["value"], "yes")
        notes = " ".join(rep["not_evaluated"])
        self.assertIn("Match block", notes)
        self.assertIn("Include", notes)

    def test_first_value_wins(self):
        _, rep = self.run_audit("PermitRootLogin no\nPermitRootLogin yes\n")
        self.assertNotIn("PermitRootLogin", self.by_key(rep))

    def test_defaults_assumed_for_raw_file(self):
        _, rep = self.run_audit("Port 22\n")
        f = self.by_key(rep)
        self.assertEqual(f["PasswordAuthentication"]["severity"], "medium")
        self.assertTrue(f["PasswordAuthentication"]["source"].startswith("default"))
        self.assertIn("KbdInteractiveAuthentication", f)

    def test_deprecated_challenge_response_alias(self):
        _, rep = self.run_audit("ChallengeResponseAuthentication yes\nPasswordAuthentication no\n")
        f = self.by_key(rep)["KbdInteractiveAuthentication"]
        self.assertIn("deprecated", f["source"])

    def test_hardened_config_has_no_medium_or_high(self):
        code, rep = self.run_audit(RAW_GOOD, "--fail-on", "medium")
        self.assertEqual(code, 0, rep)
        self.assertFalse([f for f in rep["findings"] if f["severity"] in ("medium", "high")])

    def test_effective_config_detected_and_absent_keys_not_defaulted(self):
        code, rep = self.run_audit(effective())
        self.assertTrue(rep["effective_config"])
        self.assertEqual(code, 0)
        self.assertNotIn("PermitEmptyPasswords", self.by_key(rep))

    def test_effective_root_prohibit_password_is_info(self):
        _, rep = self.run_audit(effective(permitrootlogin="prohibit-password"))
        self.assertEqual(self.by_key(rep)["PermitRootLogin"]["severity"], "info")

    def test_time_parsing(self):
        self.assertEqual(sa.to_seconds("1m30s"), 90)
        self.assertEqual(sa.to_seconds("120"), 120)
        self.assertIsNone(sa.to_seconds("soon"))

    def test_markdown_output_states_nothing_changed(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cfg"
            p.write_text(RAW_WEAK, encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                sa.main([str(p)])
        self.assertIn("This report changed nothing", buf.getvalue())
        self.assertIn("| high | PermitRootLogin | yes |", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
