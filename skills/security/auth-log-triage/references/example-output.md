# Example output (fictional)

**Host:** `app-02`, Ubuntu, SSH open to the internet. **Period:** Dec 07 00:00 to Dec 14 09:00 (+08:00). 1,912 failed logins and 9 accepted logins from 214 source addresses.

**Review first:** `198.51.100.x` failed 3 times for `deploy`, then logged in with a **password** at Dec 12 02:14. `deploy` is meant to be key-only and used by CI from `10.20.4.0/24`. Ask the CI owner whether this was them; if not, treat as a possible compromise and preserve evidence before changing anything.

| Source | Scope | Failures | Users tried | Accepted | Flags |
|---|---|---|---|---|---|
| 198.51.100.x | external | 3 | 1 | deploy (password) Dec 12 02:14 | success-after-fail, password-login |
| 203.0.113.x | external | 1,204 | 87 | 0 | brute-force, spray, root-attempt |
| 10.20.4.x | internal | 0 | 0 | deploy (publickey) ×8 | none |

**What this cannot show:** what the Dec 12 session did. Check `last -i`, sudo logs, `~deploy/.ssh/authorized_keys`, and crontabs next.

**Suggested next steps:** confirm the Dec 12 login with the CI owner today; then turn off password logins and allow SSH only from the VPN range.
