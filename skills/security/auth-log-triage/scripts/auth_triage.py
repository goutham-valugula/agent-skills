#!/usr/bin/env python3
"""Summarise OpenSSH login activity from a Linux auth log. Standard library only.

Reads /var/log/auth.log, /var/log/secure, or `journalctl -u ssh` / `-u sshd`
output that the user exported. It never contacts any IP address, never blocks
anything, and never edits the log.

    python auth_triage.py auth.log
    python auth_triage.py secure.log --threshold 10 --format json
    journalctl -u ssh --since yesterday -o short-iso | python auth_triage.py -

Flags raised per source address
  brute-force         failures >= --threshold
  spray               failures against >= --spray-users distinct usernames
  success-after-fail  an accepted login from an address that failed earlier (review first)
  root-attempt        attempts on the root account
  password-login      an accepted login that used a password rather than a key
"""
import argparse
import ipaddress
import json
import re
import sys
from collections import defaultdict

TS_SYSLOG = r"[A-Z][a-z]{2}\s+\d{1,2} \d{2}:\d{2}:\d{2}"
TS_ISO = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[+-]\d{2}:?\d{2}|Z)?"
PREFIX = rf"^(?P<ts>{TS_SYSLOG}|{TS_ISO})\s+\S+\s+sshd(?:-session)?\[\d+\]:\s+"

PATTERNS = [
    ("fail", re.compile(PREFIX + r"Failed (?P<method>password|publickey|keyboard-interactive/pam|none) for (?:invalid user )?(?P<user>\S*) from (?P<ip>\S+) port \d+")),
    ("invalid", re.compile(PREFIX + r"Invalid user (?P<user>\S*) from (?P<ip>\S+)(?: port \d+)?")),
    ("accept", re.compile(PREFIX + r"Accepted (?P<method>password|publickey|keyboard-interactive/pam|gssapi-with-mic) for (?P<user>\S+) from (?P<ip>\S+) port \d+")),
    ("maxauth", re.compile(PREFIX + r"(?:error: )?maximum authentication attempts exceeded for (?:invalid user )?(?P<user>\S*) from (?P<ip>\S+)")),
]


def mask_ip(ip):
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if addr.version == 4:
        return ".".join(ip.split(".")[:3]) + ".x"
    return str(ipaddress.ip_network(f"{ip}/48", strict=False).network_address) + "/48"


INTERNAL_NETS = [ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10", "169.254.0.0/16", "fc00::/7", "fe80::/10")]


def scope(ip):
    """internal = RFC 1918, carrier-grade NAT, unique-local or link-local; external = anything else."""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return "unknown"
    if addr.is_loopback:
        return "loopback"
    if any(addr in net for net in INTERNAL_NETS if net.version == addr.version):
        return "internal"
    return "external"


def analyse(lines, threshold=10, spray_users=5):
    sources = defaultdict(lambda: {"failures": 0, "invalid_user_attempts": 0, "users_tried": set(),
                                   "accepted": [], "first_seen": None, "last_seen": None, "root_attempts": 0,
                                   "failed_before_accept": False})
    parsed = skipped = 0
    for line in lines:
        line = line.rstrip("\n")
        for kind, rx in PATTERNS:
            m = rx.search(line)
            if not m:
                continue
            parsed += 1
            ip, user, ts = m.group("ip"), m.group("user") or "(empty)", m.group("ts")
            s = sources[ip]
            s["first_seen"] = s["first_seen"] or ts
            s["last_seen"] = ts
            if kind in ("fail", "maxauth") or kind == "invalid":
                if kind == "fail":
                    s["failures"] += 1
                if kind == "invalid":
                    s["invalid_user_attempts"] += 1
                s["users_tried"].add(user)
                if user == "root":
                    s["root_attempts"] += 1
            elif kind == "accept":
                if s["failures"] or s["invalid_user_attempts"]:
                    s["failed_before_accept"] = True
                s["accepted"].append({"time": ts, "user": user, "method": m.group("method")})
            break
        else:
            if "sshd" in line:
                skipped += 1
    return sources, parsed, skipped


def flags_for(s, threshold, spray_users):
    flags = []
    if s["accepted"] and s["failed_before_accept"]:
        flags.append("success-after-fail")
    if s["failures"] >= threshold:
        flags.append("brute-force")
    if len(s["users_tried"]) >= spray_users:
        flags.append("spray")
    if s["root_attempts"]:
        flags.append("root-attempt")
    if any(a["method"] == "password" for a in s["accepted"]):
        flags.append("password-login")
    return flags


PRIORITY = {"success-after-fail": 0, "brute-force": 1, "spray": 2, "password-login": 3, "root-attempt": 4}


def build_report(sources, parsed, skipped, threshold, spray_users, mask=False):
    rows = []
    for ip, s in sources.items():
        flags = flags_for(s, threshold, spray_users)
        rows.append({
            "source": mask_ip(ip) if mask else ip,
            "scope": scope(ip),
            "failures": s["failures"],
            "invalid_user_attempts": s["invalid_user_attempts"],
            "distinct_users_tried": len(s["users_tried"]),
            "root_attempts": s["root_attempts"],
            "accepted_logins": list(s["accepted"]),
            "first_seen": s["first_seen"],
            "last_seen": s["last_seen"],
            "flags": flags,
        })
    rows.sort(key=lambda r: (min([PRIORITY[f] for f in r["flags"]] or [9]), -r["failures"]))
    accepted = [(r["source"], a) for r in rows for a in r["accepted_logins"]]
    return {
        "lines_matched": parsed,
        "sshd_lines_not_recognised": skipped,
        "sources": len(rows),
        "total_failures": sum(r["failures"] for r in rows),
        "accepted_logins": len(accepted),
        "needs_review_first": [r["source"] for r in rows if "success-after-fail" in r["flags"]],
        "rows": rows,
        "settings": {"threshold": threshold, "spray_users": spray_users, "masked": mask},
    }


def to_markdown(rep, top):
    out = [
        f"Matched {rep['lines_matched']} sshd lines from {rep['sources']} source addresses: "
        f"{rep['total_failures']} failed logins, {rep['accepted_logins']} accepted logins.",
    ]
    if rep["sshd_lines_not_recognised"]:
        out.append(f"{rep['sshd_lines_not_recognised']} other sshd lines were not classified (normal: disconnects, session opens).")
    if rep["needs_review_first"]:
        out += ["", "**Review first:** accepted login after failures from " + ", ".join(rep["needs_review_first"]) +
                ". Confirm with the account owner before assuming compromise."]
    out += ["", "| Source | Scope | Failures | Invalid-user | Users tried | Root tries | Accepted | First seen | Last seen | Flags |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rep["rows"][:top]:
        acc = "; ".join(f"{a['user']} ({a['method']}) {a['time']}" for a in r["accepted_logins"]) or "0"
        out.append(f"| {r['source']} | {r['scope']} | {r['failures']} | {r['invalid_user_attempts']} | {r['distinct_users_tried']} | "
                   f"{r['root_attempts']} | {acc} | {r['first_seen']} | {r['last_seen']} | {', '.join(r['flags']) or '-'} |")
    if len(rep["rows"]) > top:
        out.append(f"\n{len(rep['rows']) - top} more sources not shown (use --top or --format json).")
    out.append("\nThis is a log summary, not proof of compromise or innocence. Nothing was blocked or changed.")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only OpenSSH auth log triage.")
    ap.add_argument("log", help="auth.log, secure, or journalctl output ('-' for stdin)")
    ap.add_argument("--threshold", type=int, default=10, help="failures from one source that count as brute force (default 10)")
    ap.add_argument("--spray-users", type=int, default=5, help="distinct usernames from one source that count as spraying (default 5)")
    ap.add_argument("--mask", action="store_true", help="mask source addresses in the output before sharing it")
    ap.add_argument("--top", type=int, default=25, help="rows to show in markdown (default 25)")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = ap.parse_args(argv)
    if args.log == "-":
        sources, parsed, skipped = analyse(sys.stdin, args.threshold, args.spray_users)
    else:
        with open(args.log, encoding="utf-8", errors="replace") as fh:
            sources, parsed, skipped = analyse(fh, args.threshold, args.spray_users)
    rep = build_report(sources, parsed, skipped, args.threshold, args.spray_users, args.mask)
    print(json.dumps(rep, indent=2) if args.format == "json" else to_markdown(rep, args.top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
