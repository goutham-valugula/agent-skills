# Automation & AI Integration Skills

Reviews for the automations and AI connections that now sit next to production systems.

## Available

- [n8n workflow reviewer](n8n-workflow-reviewer/SKILL.md) — find hardcoded secrets, open webhooks, risky code nodes and silent failures in exported n8n workflows. Includes a tested, read-only checker you can run in CI.
- [MCP server safety review](mcp-server-safety-review/SKILL.md) — check what an MCP server's tools can read or change, how it handles credentials, and where prompt injection could cause harm, before you connect it.

Both work on exported files and source code. They never call n8n, run a workflow, or call an MCP tool.
