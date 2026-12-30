---
name: server-health-triage
description: Diagnose a slow, full, or misbehaving Linux or Windows server from read-only command output, rank the likely causes, and propose one safe fix at a time with rollback. Use when a server is slow, a disk is filling, a service keeps failing, or monitoring raised a resource alert.
---

# Server health triage

Help an administrator find out what is wrong with a server using read-only evidence first, then fix it without making things worse. The output is a diagnosis and a change plan; this workflow does not restart services or delete files on its own.

## Inputs

The symptom (what, since when, what changed), the server's role, OS and version, and whether it is production. Then read-only output such as:

- **Linux:** `uptime`, `free -h`, `df -hT`, `df -i`, `top -b -n1 | head -40` or `ps aux --sort=-%cpu | head -20`, `ps aux --sort=-%mem | head -20`, `systemctl --failed`, `journalctl -p err -b --no-pager | tail -100`, `dmesg -T | tail -50`, `ss -tulpn`, `iostat -xz 1 3` if installed, `du -xh --max-depth=1 /var | sort -h | tail`.
- **Windows Server:** `Get-CimInstance Win32_OperatingSystem | Select LastBootUpTime,FreePhysicalMemory`, `Get-PSDrive -PSProvider FileSystem`, `Get-Process | Sort CPU -Desc | Select -First 15`, `Get-Service | Where {$_.StartType -eq 'Automatic' -and $_.Status -ne 'Running'}`, `Get-WinEvent -FilterHashtable @{LogName='System';Level=1,2} -MaxEvents 50`.

Ask the user to redact hostnames, IPs, customer names, and any secrets that appear in process arguments or logs.

## Workflow

1. **Restate the symptom and the success test** ("checkout pages load in under 2 s", "disk below 80 %").
2. **Check the four resources in order:** CPU (load versus core count, steal time on VMs), memory (available, not just free; swap activity; OOM killer lines), disk (space and inodes, I/O wait, a read-only remount), and network (listening services, connection counts). Then failed services and recent errors.
3. **Separate facts from guesses.** Tie each likely cause to the exact output line that supports it. Common patterns: log files or old backups filling `/var`, a runaway process, a memory leak with swapping, inode exhaustion from many small session or mail files, a full `/boot` blocking kernel updates, expired certificates making services fail, time drift breaking authentication.
4. **Propose one change at a time**, lowest risk first, with what it does, the expected effect, how to verify, and how to roll back. Prefer moving or compressing over deleting; never delete database, mail, or backup files without the owner's explicit approval.
5. **Ask before anything disruptive:** restarting services, killing processes, rebooting, resizing disks, or clearing caches on a production host. Suggest a maintenance window if users will be affected.
6. **After each approved change, re-check the success test** and record the result. If nothing improved, revert before trying the next idea.
7. **Prevent recurrence:** logrotate or retention settings, a monitoring threshold, or a capacity request, as appropriate.

## Output

Symptom and success test; key evidence; ranked causes with confidence; the next safe step with rollback; what was changed and verified so far; prevention ideas.

## Boundaries

Read-only by default. Never say a server is fixed until the success test passes. Escalate to the vendor or hosting provider for hardware faults, hypervisor contention, or storage-array issues.

## Example request

“Our web hosting VM became very slow this morning and the CRM on it times out. Here's the output of the Linux commands you listed. Don't restart anything yet.”
