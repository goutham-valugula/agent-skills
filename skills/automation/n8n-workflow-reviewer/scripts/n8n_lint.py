#!/usr/bin/env python3
"""Read-only review of exported n8n workflow JSON. Standard library only.

Export a workflow from the n8n editor (Download) or with
`n8n export:workflow --id=<id> --output=wf.json`, then:

    python n8n_lint.py wf.json
    python n8n_lint.py exports/*.json --format json --fail-on high

It never calls n8n, never runs a workflow, and prints secrets only in masked
form. Exit code is 1 when a finding at or above --fail-on exists, else 0.
"""
import argparse
import json
import re
import sys

SEVERITY = ["info", "low", "medium", "high"]

SECRET_PATTERNS = [
    ("OpenAI-style API key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}")),
    ("AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Stripe secret key", re.compile(r"\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}")),
    ("Bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----")),
    ("Password in URL", re.compile(r"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]{3,}@")),
]
SECRET_KEYS = re.compile(r"(?i)^(?:password|passwd|secret|client_?secret|api_?key|apikey|access_?token|auth_?token|token|private_?key)$")
EXPRESSION = re.compile(r"^=|\{\{.*\}\}")

TYPE = "n8n-nodes-base."
WEBHOOK_TYPES = {TYPE + "webhook", TYPE + "formTrigger"}
EXEC_TYPES = {TYPE + "executeCommand", TYPE + "ssh"}
CODE_TYPES = {TYPE + "code", TYPE + "function", TYPE + "functionItem"}
HTTP_TYPES = {TYPE + "httpRequest"}
NOTE_TYPES = {TYPE + "stickyNote"}
RISKY_CODE = re.compile(r"child_process|\bexecSync\b|\bspawn\(|require\(['\"]fs['\"]\)|subprocess|os\.system|\beval\(")


def mask(value):
    value = str(value)
    return value[:4] + "…" + value[-2:] if len(value) > 10 else "…" * 3


def walk(obj, path=""):
    """Yield (path, key, value) for every scalar in a nested structure."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, path.rsplit(".", 1)[-1].split("[")[0], obj


def header_pairs(params):
    """Literal header name/value pairs from an HTTP Request node."""
    for group in ("headerParameters", "headerParametersUi"):
        for p in (params.get(group) or {}).get("parameters", []) or []:
            if isinstance(p, dict):
                yield str(p.get("name", "")), p.get("value", "")


def lint(wf, label):
    out = []
    nodes = wf.get("nodes") or []
    conns = wf.get("connections") or {}
    settings = wf.get("settings") or {}

    def add(sev, node, check, detail, fix):
        out.append({"workflow": label, "severity": sev, "node": node, "check": check, "detail": detail, "suggested_fix": fix})

    incoming, outgoing = set(), set()
    for src, kinds in conns.items():
        for branches in (kinds or {}).values():
            for branch in branches or []:
                for c in branch or []:
                    if isinstance(c, dict) and c.get("node"):
                        outgoing.add(src)
                        incoming.add(c["node"])

    working = [n for n in nodes if n.get("type") not in NOTE_TYPES]
    for n in nodes:
        name, ntype, params = n.get("name", "?"), n.get("type", ""), n.get("parameters") or {}
        if ntype in NOTE_TYPES:
            continue

        for path, key, value in walk(params, "parameters"):
            if not isinstance(value, str) or not value or EXPRESSION.search(value):
                continue
            hit = next((label_ for label_, rx in SECRET_PATTERNS if rx.search(value)), None)
            if hit:
                add("high", name, "hardcoded-secret", f"{hit} at {path} ({mask(value)})",
                    "Move it into an n8n credential, rotate the exposed value, and re-export")
            elif SECRET_KEYS.match(key) and len(value) >= 6:
                add("high", name, "hardcoded-secret", f"Literal value in '{key}' at {path} ({mask(value)})",
                    "Move it into an n8n credential and rotate it")
        for hname, hval in header_pairs(params):
            if hname.lower() in ("authorization", "x-api-key", "api-key", "x-auth-token") and isinstance(hval, str) \
                    and hval and not EXPRESSION.search(hval) and not any(rx.search(hval) for _, rx in SECRET_PATTERNS):
                add("high", name, "hardcoded-secret", f"Literal '{hname}' header ({mask(hval)})",
                    "Use Header Auth or a predefined credential type instead of a typed header")

        if ntype in WEBHOOK_TYPES and n.get("disabled") is not True:
            auth = params.get("authentication", "none")
            if auth in ("none", None, ""):
                add("high" if ntype == TYPE + "webhook" else "medium", name, "unauthenticated-webhook",
                    f"Webhook path '{params.get('path', '?')}' accepts requests without authentication",
                    "Set Authentication to Header Auth, Basic Auth or JWT, or validate a signature in the next node")

        if ntype in EXEC_TYPES and n.get("disabled") is not True:
            add("high", name, "shell-execution", f"{ntype.replace(TYPE, '')} node runs commands on a host",
                "Confirm the command takes no untrusted input from a trigger, or replace it with a safer node")

        if ntype in CODE_TYPES:
            code = " ".join(str(params.get(k, "")) for k in ("jsCode", "pythonCode", "functionCode"))
            m = RISKY_CODE.search(code)
            if m:
                add("high", name, "risky-code", f"Code uses '{m.group(0)}'",
                    "Remove it, or document why it is safe and limit the input that reaches it")

        if ntype in HTTP_TYPES:
            opts = params.get("options") or {}
            if not n.get("retryOnFail"):
                add("low", name, "no-retry", "HTTP Request has Retry On Fail off",
                    "Turn on Retry On Fail (for example 3 tries, 2 to 5 s wait) for idempotent calls")
            if "timeout" not in opts:
                add("low", name, "no-timeout", "HTTP Request has no explicit timeout", "Set Options > Timeout")
            if opts.get("allowUnauthorizedCerts") or params.get("allowUnauthorizedCerts"):
                add("medium", name, "tls-verification-off", "Ignores TLS certificate errors",
                    "Turn it off and fix the certificate, or pin the internal CA")

        if n.get("continueOnFail") or n.get("onError") in ("continueRegularOutput", "continueErrorOutput"):
            mode = n.get("onError") or "continueOnFail"
            sev = "info" if mode == "continueErrorOutput" else "low"
            add(sev, name, "errors-continue", f"On Error is '{mode}'",
                "Make sure a later node checks for the error, or route the error output somewhere visible")

        if n.get("disabled"):
            add("info", name, "disabled-node", "Node is disabled", "Delete it if it is no longer needed")
        elif len(working) > 1 and name not in incoming and name not in outgoing:
            add("low", name, "orphan-node", "Node has no connections", "Connect it or delete it")

    if not settings.get("errorWorkflow"):
        add("medium", "(workflow)", "no-error-workflow", "No error workflow is set, so failures may go unnoticed",
            "Workflow Settings > Error Workflow, pointing to one that alerts you")
    if wf.get("pinData"):
        add("medium", "(workflow)", "pinned-data-in-export", f"Export carries pinned data for {len(wf['pinData'])} node(s)",
            "Check it holds no real customer or personal data before sharing; unpin and re-export if it does")
    if settings.get("saveDataSuccessExecution") == "all" or settings.get("saveManualExecutions"):
        add("info", "(workflow)", "execution-data-retention", "Successful or manual execution data is saved",
            "Check retention suits any personal data the workflow handles")
    order = {s: i for i, s in enumerate(reversed(SEVERITY))}
    return sorted(out, key=lambda f: order[f["severity"]])


def load(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    items = data if isinstance(data, list) else data.get("data", [data]) if isinstance(data, dict) and "nodes" not in data else [data]
    return [(f"{path}::{wf.get('name', i)}", wf) for i, wf in enumerate(items) if isinstance(wf, dict)]


def to_markdown(findings, count):
    lines = [f"Reviewed {count} workflow(s). Findings: " +
             ", ".join(f"{sum(f['severity'] == s for f in findings)} {s}" for s in reversed(SEVERITY)), "",
             "| Severity | Workflow | Node | Check | Detail | Suggested fix |", "|---|---|---|---|---|---|"]
    for f in findings:
        lines.append(f"| {f['severity']} | {f['workflow']} | {f['node']} | {f['check']} | {f['detail']} | {f['suggested_fix']} |")
    lines.append("\nNothing in n8n was changed. Secrets are shown masked; rotate any that were exported in plain text.")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only review of exported n8n workflows.")
    ap.add_argument("files", nargs="+", help="exported workflow JSON files")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--fail-on", choices=SEVERITY, default="high")
    args = ap.parse_args(argv)
    findings, count = [], 0
    for path in args.files:
        for label, wf in load(path):
            count += 1
            findings += lint(wf, label)
    print(json.dumps({"workflows": count, "findings": findings}, indent=2) if args.format == "json" else to_markdown(findings, count))
    threshold = SEVERITY.index(args.fail_on)
    return 1 if any(SEVERITY.index(f["severity"]) >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
