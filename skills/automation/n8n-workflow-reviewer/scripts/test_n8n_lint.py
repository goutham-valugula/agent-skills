import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import n8n_lint as nl

FAKE_KEY = "sk-proj-" + "A1b2C3d4E5f6G7h8I9j0K1l2"


def node(name, ntype, **kw):
    base = {"name": name, "type": "n8n-nodes-base." + ntype, "typeVersion": 1, "position": [0, 0], "parameters": {}}
    base.update(kw)
    return base


def link(*names):
    conns = {}
    for a, b in zip(names, names[1:]):
        conns.setdefault(a, {"main": [[]]})["main"][0].append({"node": b, "type": "main", "index": 0})
    return conns


RISKY = {
    "name": "Lead intake",
    "nodes": [
        node("Webhook", "webhook", parameters={"path": "leads", "httpMethod": "POST"}),
        node("Call API", "httpRequest", parameters={
            "url": "https://api.example.com/v1/x",
            "headerParameters": {"parameters": [{"name": "Authorization", "value": "Bearer " + "z" * 32},
                                                {"name": "X-Api-Key", "value": "plainkey123456"}]},
            "options": {"allowUnauthorizedCerts": True}}),
        node("Code", "code", parameters={"jsCode": "const { execSync } = require('child_process'); return items;"}),
        node("Shell", "executeCommand", parameters={"command": "ls {{$json.path}}"}),
        node("Set", "set", parameters={"values": {"string": [{"name": "apiKey", "value": FAKE_KEY}]}}, onError="continueRegularOutput"),
        node("Old", "noOp", disabled=True),
        node("Stray", "noOp"),
        node("Note", "stickyNote", parameters={"content": "password: hunter2hunter2"}),
    ],
    "connections": link("Webhook", "Call API", "Code", "Shell", "Set"),
    "settings": {},
    "pinData": {"Webhook": [{"json": {"email": "someone@example.com"}}]},
}

CLEAN = {
    "name": "Nightly report",
    "nodes": [
        node("Schedule", "scheduleTrigger"),
        node("Fetch", "httpRequest", retryOnFail=True, maxTries=3,
             parameters={"url": "https://api.example.com/report", "authentication": "predefinedCredentialType",
                         "options": {"timeout": 10000}},
             credentials={"httpHeaderAuth": {"id": "1", "name": "Report API"}}),
        node("Secured hook", "webhook", parameters={"path": "ok", "authentication": "headerAuth"}),
        node("Expr", "set", parameters={"values": {"string": [{"name": "token", "value": "={{ $credentials.token }}"}]}}),
    ],
    "connections": link("Schedule", "Fetch", "Expr") | link("Secured hook", "Expr"),
    "settings": {"errorWorkflow": "42"},
}


class LintTests(unittest.TestCase):
    def run_lint(self, data, *extra):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "wf.json"
            p.write_text(json.dumps(data), encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = nl.main([str(p), "--format", "json", *extra])
        return code, json.loads(buf.getvalue())

    def checks(self, rep):
        return {(f["node"], f["check"]) for f in rep["findings"]}

    def test_risky_workflow(self):
        code, rep = self.run_lint(RISKY)
        c = self.checks(rep)
        self.assertEqual(code, 1)
        for expected in [("Webhook", "unauthenticated-webhook"), ("Call API", "hardcoded-secret"),
                         ("Call API", "tls-verification-off"), ("Call API", "no-retry"), ("Call API", "no-timeout"),
                         ("Code", "risky-code"), ("Shell", "shell-execution"), ("Set", "hardcoded-secret"),
                         ("Set", "errors-continue"), ("Old", "disabled-node"), ("Stray", "orphan-node"),
                         ("(workflow)", "no-error-workflow"), ("(workflow)", "pinned-data-in-export")]:
            self.assertIn(expected, c)

    def test_both_header_secrets_found_once_each(self):
        _, rep = self.run_lint(RISKY)
        api = [f for f in rep["findings"] if f["node"] == "Call API" and f["check"] == "hardcoded-secret"]
        self.assertEqual(len(api), 2)

    def test_secrets_are_masked(self):
        _, rep = self.run_lint(RISKY)
        dump = json.dumps(rep)
        self.assertNotIn(FAKE_KEY, dump)
        self.assertNotIn("plainkey123456", dump)

    def test_sticky_notes_ignored(self):
        _, rep = self.run_lint(RISKY)
        self.assertNotIn("Note", {f["node"] for f in rep["findings"]})

    def test_clean_workflow_passes(self):
        code, rep = self.run_lint(CLEAN, "--fail-on", "low")
        self.assertEqual(code, 0, rep)
        self.assertEqual(rep["findings"], [])

    def test_list_and_cli_export_shapes(self):
        _, rep = self.run_lint([RISKY, CLEAN])
        self.assertEqual(rep["workflows"], 2)
        _, rep = self.run_lint({"data": [CLEAN]})
        self.assertEqual(rep["workflows"], 1)

    def test_markdown(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "wf.json"
            p.write_text(json.dumps(RISKY), encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                nl.main([str(p)])
        self.assertIn("Nothing in n8n was changed", buf.getvalue())
        self.assertNotIn(FAKE_KEY, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
