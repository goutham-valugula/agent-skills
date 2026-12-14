#!/usr/bin/env python3
"""Read-only review of an OpenSSH server configuration. Standard library only.

Best input is the *effective* configuration printed by `sudo sshd -T`
(lowercase "keyword value" lines, Match blocks and Includes already resolved).
A raw sshd_config file also works, with limits: Include files are not followed,
Match blocks are reported but not evaluated, and keywords that are absent are
assumed to have the upstream OpenSSH default (distributions often change it).

    sudo sshd -T > effective.txt
    python sshd_audit.py effective.txt
    python sshd_audit.py /etc/ssh/sshd_config --format json --fail-on high

The script never changes the file, never restarts sshd, and never connects to
any host. Exit code is 1 when a finding at or above --fail-on exists, else 0.
"""
import argparse
import json
import re
import sys

SEVERITY = ["info", "low", "medium", "high"]

# Upstream OpenSSH defaults for the keywords checked (sshd_config(5)).
DEFAULTS = {
    "permitrootlogin": "prohibit-password",
    "passwordauthentication": "yes",
    "kbdinteractiveauthentication": "yes",
    "permitemptypasswords": "no",
    "pubkeyauthentication": "yes",
    "hostbasedauthentication": "no",
    "x11forwarding": "no",
    "maxauthtries": "6",
    "logingracetime": "120",
    "allowtcpforwarding": "yes",
    "clientaliveinterval": "0",
    "permituserenvironment": "no",
    "loglevel": "INFO",
}

# Keywords that may appear many times and accumulate.
MULTI = {"allowusers", "allowgroups", "denyusers", "denygroups", "include", "hostkey",
         "listenaddress", "port", "acceptenv", "subsystem", "setenv"}

WEAK_CIPHERS = re.compile(r"(-cbc$|^3des|^arcfour|^blowfish|^cast128)")
WEAK_MACS = re.compile(r"(md5|ripemd|sha1-96|^hmac-sha1$|^hmac-sha1-etm@openssh\.com$|umac-64)")
WEAK_KEX = re.compile(r"(diffie-hellman-group1-sha1|diffie-hellman-group14-sha1|diffie-hellman-group-exchange-sha1|gss-.*-sha1)")

TIME_UNITS = {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}


def to_seconds(value):
    """Parse sshd time format such as 90, 1m30s or 2h. Returns None if unreadable."""
    total, matched = 0, False
    for num, unit in re.findall(r"(\d+)([smhdwSMHDW]?)", value):
        total += int(num) * TIME_UNITS[unit.lower()]
        matched = True
    return total if matched and re.fullmatch(r"(\d+[smhdwSMHDW]?)+", value) else None


def parse(text):
    """Return (settings, notes). First value wins, as sshd does, except MULTI keywords."""
    settings, notes, in_match = {}, [], None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#", 1)[0].strip() if not raw.lstrip().startswith("#") else ""
        if not line:
            continue
        parts = re.split(r"\s*=\s*|\s+", line, maxsplit=1)
        key = parts[0].lower()
        value = parts[1].strip().strip('"') if len(parts) > 1 else ""
        if key == "match":
            in_match = value
            notes.append(f"line {lineno}: Match block '{value}' not evaluated; run `sshd -T -C user=...,host=...,addr=...` to see its effect")
            continue
        if in_match:
            continue
        if key == "include":
            notes.append(f"line {lineno}: Include '{value}' not followed; run `sudo sshd -T` for the effective configuration")
        if key in MULTI:
            settings.setdefault(key, []).append(value)
        elif key not in settings:
            settings[key] = value
    return settings, notes


def looks_effective(text):
    """sshd -T prints many lowercase keywords, always including these two, and no Match lines."""
    keys = [l.split()[0] for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    return (len(keys) >= 30 and all(k == k.lower() for k in keys)
            and {"permitrootlogin", "passwordauthentication"} <= set(keys) and "match" not in keys)


def finding(severity, keyword, value, issue, fix, source):
    return {"severity": severity, "keyword": keyword, "value": value, "issue": issue,
            "suggested_change": fix, "source": source}


def audit(settings, effective):
    out = []

    def get(key):
        if key in settings:
            v = settings[key]
            return (v[-1] if isinstance(v, list) else v), "config"
        if effective:
            return None, "absent"
        return DEFAULTS.get(key), "default (assumed; verify with sshd -T)"

    def low(v):
        return (v or "").lower()

    root, src = get("permitrootlogin")
    if low(root) == "yes":
        out.append(finding("high", "PermitRootLogin", root, "Root can log in directly, including with a password if password logins are on.",
                           "PermitRootLogin no (or prohibit-password if root key logins are needed)", src))
    elif low(root) in ("prohibit-password", "without-password", "forced-commands-only"):
        out.append(finding("info", "PermitRootLogin", root, "Root can log in with a key. Prefer named accounts plus sudo for an audit trail.",
                           "PermitRootLogin no, once named admin accounts with sudo exist", src))

    pw, src = get("passwordauthentication")
    if low(pw) == "yes":
        sev = "high" if low(root) == "yes" else "medium"
        out.append(finding(sev, "PasswordAuthentication", pw, "Password logins allow online guessing; keys are much harder to brute-force.",
                           "PasswordAuthentication no, after every admin has a working key", src))

    if "kbdinteractiveauthentication" not in settings and "challengeresponseauthentication" in settings:
        kbd, src = settings["challengeresponseauthentication"], "config (deprecated ChallengeResponseAuthentication)"
    else:
        kbd, src = get("kbdinteractiveauthentication")
    if low(kbd) == "yes":
        out.append(finding("medium", "KbdInteractiveAuthentication", kbd,
                           "Keyboard-interactive auth can still accept passwords through PAM even when PasswordAuthentication is no.",
                           "KbdInteractiveAuthentication no, unless it carries a second factor you rely on", src))

    empty, src = get("permitemptypasswords")
    if low(empty) == "yes":
        out.append(finding("high", "PermitEmptyPasswords", empty, "Accounts with an empty password can log in.", "PermitEmptyPasswords no", src))

    hb, src = get("hostbasedauthentication")
    if low(hb) == "yes":
        out.append(finding("medium", "HostbasedAuthentication", hb, "Trusts other hosts to vouch for users; one compromised host can open this one.",
                           "HostbasedAuthentication no", src))

    pk, src = get("pubkeyauthentication")
    if low(pk) == "no":
        out.append(finding("medium", "PubkeyAuthentication", pk, "Key logins are off, which pushes users to passwords.", "PubkeyAuthentication yes", src))

    env, src = get("permituserenvironment")
    if low(env) not in ("", "no", "none"):
        out.append(finding("medium", "PermitUserEnvironment", env, "Users can set environment variables such as LD_PRELOAD at login.",
                           "PermitUserEnvironment no", src))

    x11, src = get("x11forwarding")
    if low(x11) == "yes":
        out.append(finding("low", "X11Forwarding", x11, "X11 forwarding widens what a compromised session can reach. Rarely needed on servers.",
                           "X11Forwarding no", src))

    tries, src = get("maxauthtries")
    if tries and tries.isdigit() and int(tries) > 4:
        out.append(finding("low", "MaxAuthTries", tries, "Many attempts per connection make guessing cheaper.", "MaxAuthTries 3 or 4", src))

    grace, src = get("logingracetime")
    secs = to_seconds(grace) if grace else None
    if secs is not None and (secs == 0 or secs > 60):
        out.append(finding("low", "LoginGraceTime", grace, "Long or unlimited time to authenticate keeps unauthenticated connections open.",
                           "LoginGraceTime 30 to 60", src))

    fwd, src = get("allowtcpforwarding")
    if low(fwd) in ("yes", "all"):
        out.append(finding("info", "AllowTcpForwarding", fwd, "Users can tunnel traffic through this host. Fine for jump hosts, worth limiting elsewhere.",
                           "AllowTcpForwarding no, or allow it only in a Match block for the users who need it", src))

    alive, src = get("clientaliveinterval")
    if alive is not None and to_seconds(alive) == 0:
        out.append(finding("info", "ClientAliveInterval", alive, "Idle or dead sessions are never timed out by sshd.",
                           "ClientAliveInterval 300 with ClientAliveCountMax 2 (match your idle-session policy)", src))

    level, src = get("loglevel")
    if low(level) in ("quiet", "fatal", "error"):
        out.append(finding("low", "LogLevel", level, "Too little logging to investigate logins later.", "LogLevel INFO or VERBOSE", src))

    if not any(k in settings for k in ("allowusers", "allowgroups")):
        out.append(finding("info", "AllowUsers/AllowGroups", "not set", "Any local account with a valid credential can log in over SSH.",
                           "AllowGroups with a dedicated group such as ssh-users", "absent"))

    for key, pattern, label in (("ciphers", WEAK_CIPHERS, "ciphers"), ("macs", WEAK_MACS, "MACs"), ("kexalgorithms", WEAK_KEX, "key exchange algorithms")):
        if key in settings:
            weak = [a for a in re.split(r"[,\s]+", settings[key]) if a and pattern.search(a.lstrip("+-^"))]
            if weak:
                out.append(finding("medium", key, ", ".join(weak), f"Legacy {label} are enabled.",
                                   f"Remove {', '.join(weak)} after checking no old client depends on them", "config"))

    if low(settings.get("protocol")) in ("1", "1,2", "2,1"):
        out.append(finding("high", "Protocol", settings["protocol"], "SSH protocol 1 is broken. Modern OpenSSH ignores this keyword; the server may be very old.",
                           "Upgrade OpenSSH and remove the Protocol line", "config"))

    order = {s: i for i, s in enumerate(reversed(SEVERITY))}
    return sorted(out, key=lambda f: order[f["severity"]])


def to_markdown(findings, notes, effective):
    lines = [f"Input type: {'effective config (sshd -T)' if effective else 'raw sshd_config'}", ""]
    counts = {s: sum(f["severity"] == s for f in findings) for s in reversed(SEVERITY)}
    lines.append("Findings: " + ", ".join(f"{n} {s}" for s, n in counts.items()))
    lines += ["", "| Severity | Keyword | Current | Issue | Suggested change | Source |", "|---|---|---|---|---|---|"]
    for f in findings:
        lines.append(f"| {f['severity']} | {f['keyword']} | {f['value']} | {f['issue']} | {f['suggested_change']} | {f['source']} |")
    if notes:
        lines += ["", "Not evaluated:"] + [f"- {n}" for n in notes]
    lines += ["", "Review every change and keep a second session open before reloading sshd. This report changed nothing."]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only OpenSSH server configuration review.")
    ap.add_argument("config", help="sshd -T output or an sshd_config file ('-' for stdin)")
    ap.add_argument("--input", choices=["auto", "effective", "raw"], default="auto",
                    help="effective = sshd -T output; raw = an sshd_config file (default: detect)")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--fail-on", choices=SEVERITY, default="high", help="exit 1 if a finding at or above this severity exists")
    args = ap.parse_args(argv)
    if args.config == "-":
        text = sys.stdin.read()
    else:
        with open(args.config, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    settings, notes = parse(text)
    effective = looks_effective(text) if args.input == "auto" else args.input == "effective"
    findings = audit(settings, effective)
    if args.format == "json":
        print(json.dumps({"effective_config": effective, "findings": findings, "not_evaluated": notes}, indent=2))
    else:
        print(to_markdown(findings, notes, effective))
    threshold = SEVERITY.index(args.fail_on)
    return 1 if any(SEVERITY.index(f["severity"]) >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
