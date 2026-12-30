---
name: ssh-hardening-review
description: Review the OpenSSH server settings of a Linux or BSD host you administer and produce a prioritised, reversible hardening plan without locking anyone out. Use when auditing SSH exposure, preparing a server for production, or answering a security questionnaire about remote access.
---

# SSH hardening review

Help a system administrator review how SSH logins are allowed on a host they are responsible for, and plan safe changes. The result is a findings table and a change plan for a person to apply. It is not a penetration test, a compliance certificate, or a change made on the host.

## Inputs

Ask for the smallest useful evidence, in this order of preference:

1. The **effective configuration**, produced on the host with `sudo sshd -T` (it resolves `Include` files and defaults). For a user or address that a `Match` block covers, also `sudo sshd -T -C user=NAME,host=HOST,addr=IP`.
2. If that is not possible, the raw `/etc/ssh/sshd_config` plus any files it includes, such as `/etc/ssh/sshd_config.d/*.conf`.
3. Context: what the host does, who logs in and how (keys, passwords, a bastion, an MFA product), whether automation such as backups or CI connects over SSH, and the OpenSSH version (`ssh -V`).

Never ask for private keys, passwords, `authorized_keys` contents, or `/etc/shadow`. Ask the user to remove public IP addresses and hostnames from what they share if they would rather not disclose them.

## Workflow

1. **Confirm scope and authority.** Review only hosts the user administers or is authorised to assess. If it is someone else's system, stop.
2. **Run the checker if Python is available.** `python scripts/sshd_audit.py effective.txt` reads `sshd -T` output or an `sshd_config` and writes a severity-ranked table; `--format json` gives machine-readable output and `--fail-on medium` makes it usable in CI. It never changes the file. Explain its findings; do not re-derive them by hand. Without Python, check the same keywords manually.
3. **Know the config rules before judging.** For most keywords sshd uses the *first* value it finds, so an early line or an included file can override a later line. `Match` blocks override global values for the users or addresses they match. A raw file therefore may not show what sshd actually does; say so whenever you did not get `sshd -T` output.
4. **Rank by real exposure.** Direct root login, password or keyboard-interactive logins reachable from the internet, empty passwords, and legacy ciphers or key exchange matter most. Forwarding, X11, idle timeouts and login grace time are secondary. Internal-only hosts behind a VPN or bastion still deserve key-only logins, but the urgency is lower; say which assumption you used.
5. **Plan changes that cannot lock the user out.** For each change give the exact line, why it helps, who it could break (for example an old backup appliance that only speaks `diffie-hellman-group14-sha1`), and how to undo it. Order: create and test named admin accounts with keys and sudo first, then disable passwords, then disable root login, then tighten algorithms.
6. **Give a safe apply procedure.** Back up the file, edit, run `sudo sshd -t` to validate syntax, reload (not restart) the service, and test a **new** login from a second terminal while the first session stays open. Only then close the original session.
7. **Hand back.** Do not edit the file, restart services, change firewall rules, or run commands on the host yourself unless the user explicitly asks and the tool is available. Even then, change one item at a time.

## Output

1. One line on the host's role and input type (effective config or raw file).
2. A findings table: severity, keyword, current value, why it matters, suggested change, and whether the value came from the config or an assumed default.
3. A change plan in the safe order above, each with a rollback line.
4. What was not checked: `Match` blocks not evaluated, firewall or fail2ban rules, MFA, key hygiene in `authorized_keys`, and OS patch level.

## Boundaries

- Defensive use on systems the user is authorised to administer only.
- A clean report does not prove the host is secure; it covers SSH daemon settings only.
- Do not recommend changing the SSH port as a security control; at most mention it reduces log noise.
- Never claim a change was applied or tested unless the user confirms the new login worked.

## Example request

“Here's `sshd -T` from our Ubuntu 24.04 web server. Only our three admins log in, from the office VPN, and a backup server pulls files with rsync over SSH. Rank the risks and give me a change plan that won't lock us out.”

## Output shape

See [references/example-output.md](references/example-output.md) for structure. All hosts and values in it are fictional.
