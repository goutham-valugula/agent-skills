---
name: mcp-server-safety-review
description: Review a Model Context Protocol (MCP) server's code and tool list before connecting it to an AI assistant, checking what each tool can read or change, how credentials are handled, and where prompt injection or over-broad access could cause harm. Use when building, installing, or approving an MCP server for a team, especially one that touches production systems such as a CRM, servers, or mail.
---

# MCP server safety review

Help a developer or IT owner decide whether an MCP server is safe enough to connect, and what to change first. The output is a tool-by-tool risk table and a short fix list. It does not run the server or call its tools.

## Inputs

- The server's source code or repository, its tool list with descriptions and input schemas, and its configuration (transport, environment variables, which accounts it uses).
- What it connects to (a CRM database, a server shell, mail, a cloud account), and which data is sensitive.
- Who will use it, from which clients, and whether the server is local (stdio) or remote (HTTP).

Ask the user to replace real keys and connection strings with placeholders before sharing config.

## Review checklist

1. **Inventory each tool:** read-only or write, what it can reach, and the worst realistic outcome if it is called with hostile arguments. Destructive or irreversible tools (delete, send, pay, run a command, change permissions) need the most scrutiny.
2. **Least privilege.** The server's own credentials should allow only what its tools need. A reporting server should use a read-only database user or API role, never an admin account. Prefer separate credentials per environment.
3. **Input handling.** Look for shell commands, SQL, file paths or URLs built from tool arguments without validation. Flag string-built SQL, `shell=True`, path traversal, and server-side requests to arbitrary URLs.
4. **Prompt-injection exposure.** If a tool returns content written by outsiders (emails, tickets, CRM notes, web pages), an assistant may read instructions planted there. Pair such tools with write tools only behind a human confirmation step, and keep descriptions factual.
5. **Secrets.** Credentials come from the environment or a secret store, are never returned in tool output or logs, and are not committed to the repository. Check `.gitignore` and the history for leaked `.env` files.
6. **Transport and authentication.** Remote HTTP servers need authentication (OAuth or at least a strong token), TLS, origin checks, and rate limits. Local stdio servers inherit the user's permissions; say so.
7. **Output size and data minimisation.** Tools should return only needed fields and cap rows, so personal data is not pulled into the conversation unnecessarily.
8. **Logging and audit.** Tool calls with arguments (minus secrets) are logged, so actions can be traced.
9. **Supply chain.** Pinned dependencies, a known maintainer, and no install scripts that fetch remote code.

## Output

A risk table (tool, access, worst outcome, current safeguard, fix, priority); the top three fixes; and a go, go-with-changes, or do-not-connect recommendation with the reason.

## Boundaries

Static review only. Do not run the server against production, call its tools, or test injection against real data. A review lowers risk; it does not certify the server.

## Example request

“I built an MCP server that lets our AI assistant query our CRM's MySQL database for sales reports and also update ticket status. Here's the code and tool list. What must I fix before my team uses it?”
