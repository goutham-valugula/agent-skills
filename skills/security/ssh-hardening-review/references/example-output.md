# Example output (fictional)

**Host:** `web-01`, public web server, admins connect over the office VPN. **Input:** effective config from `sshd -T`.

Findings: 0 high, 2 medium, 1 low, 2 info.

| Severity | Keyword | Current | Why it matters | Suggested change | Source |
|---|---|---|---|---|---|
| medium | PasswordAuthentication | yes | Passwords can be guessed online; keys cannot be guessed in practice. | `PasswordAuthentication no` after all three admins test a key login | config |
| medium | kexalgorithms | diffie-hellman-group14-sha1 | Legacy SHA-1 key exchange. | Remove it, after checking the backup server's client supports `curve25519-sha256` | config |
| low | MaxAuthTries | 6 | More guesses per connection. | `MaxAuthTries 3` | config |
| info | PermitRootLogin | prohibit-password | Root can log in with a key; named accounts give a better audit trail. | `PermitRootLogin no` once sudo accounts are in place | config |
| info | AllowUsers/AllowGroups | not set | Any local account with a valid key can log in. | `AllowGroups ssh-users` and add the three admins and the backup account | absent |

## Change plan (in this order)

1. Add `ssh-users` group; add the admins and `backup`. Rollback: remove the group.
2. Each admin confirms a key login works. No change to sshd yet.
3. Add `AllowGroups ssh-users`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `MaxAuthTries 3` in `/etc/ssh/sshd_config.d/10-hardening.conf`. Run `sudo sshd -t`, `sudo systemctl reload ssh`, test a new login in a second terminal. Rollback: delete the file and reload.
4. After a week with no problems, `PermitRootLogin no`. Rollback: comment it out and reload.
5. Ask the backup vendor which key exchange the appliance supports before removing `diffie-hellman-group14-sha1`.

**Not checked:** firewall and VPN rules, fail2ban, `authorized_keys` hygiene, OS patch level.
