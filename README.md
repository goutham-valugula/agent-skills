# Agent Skills by Gautix — Workflows for Decisions and Delivery

<p align="center">
  <img src="assets/gautix-agent-skills-banner.svg" alt="Gautix: practical AI agent skills for analysis, product discovery, planning, and execution" width="100%">
</p>

<p align="center">
  <strong>Turn messy inputs into clearer decisions and work you can verify.</strong><br>
  A portable library of focused <code>SKILL.md</code> workflows for AI agents—from product discovery and management reports to planning, design review, and everyday work.
</p>

<p align="center">
  <a href="https://github.com/goutham-valugula/agent-skills/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/goutham-valugula/agent-skills?style=for-the-badge&color=ffb84d"></a>
  <a href="https://github.com/goutham-valugula/agent-skills/network/members"><img alt="GitHub forks" src="https://img.shields.io/github/forks/goutham-valugula/agent-skills?style=for-the-badge&color=7b61ff"></a>
  <img alt="Agent Skills format" src="https://img.shields.io/badge/format-SKILL.md-16a085?style=for-the-badge">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-2d7ff9?style=for-the-badge"></a>
</p>

**Agent Skills by Gautix** is the collection name. The GitHub URL remains `goutham-valugula/agent-skills`, preserving existing links and the searchable phrase “agent skills.” These are reusable instructions, not standalone apps or magic capabilities: each workflow explains when it fits, what evidence to use, how to work through the task, and what a reviewable result should contain. Tool access still depends on the assistant you use.

## Start here

| If you need to… | Try this workflow |
|---|---|
| Turn business data into an executive-ready analysis | [Decision Report Studio](skills/analysis/decision-report-studio/SKILL.md) |
| Evaluate a product idea before building | [Evidence to Experiment](skills/product-discovery/evidence-to-experiment/SKILL.md) |
| Create a clear first-version product brief | [Lean Product Brief](skills/product-strategy/lean-product-brief/SKILL.md) |
| Challenge a strategy before committing time or money | [Strategy Red Team](skills/product-strategy/strategy-red-team/SKILL.md) |
| Compare competitors and alternatives | [Competitor Landscape Report](skills/analysis/competitor-landscape-report/SKILL.md) |
| Plan a realistic week around real capacity | [Weekly Outcome Planner](skills/planning/weekly-outcome-planner/SKILL.md) |
| Improve and visually review a web interface | [Design to Ship Reviewer](skills/design-development/design-to-ship-reviewer/SKILL.md) |

### Use a skill in one prompt

1. Open a workflow from the index below and provide its `SKILL.md` to an assistant that supports reusable skills.
2. Give it the relevant task context and files, plus any constraints or tool permissions.
3. Ask for the workflow by name. Review important calculations, sources, assumptions, and proposed actions.

Example:

```text
Use the Evidence to Experiment skill on these customer notes.
Separate direct evidence from assumptions, rank the riskiest assumptions,
and propose one low-cost behavioral test with clear pass/fail criteria.
Do not contact anyone or publish anything.
```

The workflows aim to make uncertainty visible and keep consequential actions reviewable. They do not guarantee correct output, replace qualified professionals, or grant the assistant access or permission it does not already have. Many new product-management workflows are still drafts and have not yet been evaluated on representative tasks; see [research notes](RESEARCH.md).

## Browse by domain

Start with a work area, then choose just one skill:

- **[Accounting & Finance](skills/accounting-finance/README.md):** have an AI agent compare exported bank and bookkeeping records, suggest matches, and flag exceptions for human review.
- **[Design & Development](skills/design-development/README.md):** review and improve an interface with browser evidence.
- **[NDT Inspection Services](skills/ndt-inspection/README.md):** draft invoices from field timesheets against a customer PO, extract PO rates, reconcile RT film and consumables, and check PO balance.
- **Communication, planning, learning, and daily work:** choose from the individual skills below.

Each skill is a standalone folder with its own `SKILL.md`. You can take just one skill; you do not need to use or install the whole collection. New industry folders will be added when there is a distinct, useful workflow for that domain—not just to fill a category.

## Browse the collection

Start with the job you need done. Each link opens a standalone skill; install or share only the ones you need. The product workflows are drafts until evaluated on representative tasks.

| Area | Workflow | What it does |
|---|---|---|
| Analysis | [Decision Report Studio](skills/analysis/decision-report-studio/SKILL.md) | Turn source data into a reconciled, decision-ready management report. |
| Analysis | [SWOT Decision Report](skills/analysis/swot-decision-report/SKILL.md) | Build an evidence-backed SWOT and convert implications into testable actions. |
| Analysis | [Competitor Landscape Report](skills/analysis/competitor-landscape-report/SKILL.md) | Compare competitors and substitutes with dated sources and explicit unknowns. |
| Discovery | [Evidence to Experiment](skills/product-discovery/evidence-to-experiment/SKILL.md) | Prioritize risky assumptions and design behavior-based validation tests. |
| Discovery | [Customer Interview Guide](skills/product-discovery/customer-interview-guide/SKILL.md) | Prepare neutral interviews about real user behavior and workarounds. |
| Discovery | [Interview Synthesis](skills/product-discovery/interview-synthesis/SKILL.md) | Synthesize interviews while retaining evidence, exceptions, and sample limits. |
| Discovery | [Opportunity Tree](skills/product-discovery/opportunity-tree/SKILL.md) | Connect user outcomes to evidence-backed opportunities, solutions, and tests. |
| Product strategy | [Lean Product Brief](skills/product-strategy/lean-product-brief/SKILL.md) | Frame the user problem, measurable outcome, first scope, and non-goals. |
| Product strategy | [Feature Priority Brief](skills/product-strategy/feature-priority-brief/SKILL.md) | Prioritize user opportunities transparently without false-precision scoring. |
| Product strategy | [Outcome Roadmap](skills/product-strategy/outcome-roadmap/SKILL.md) | Build a flexible roadmap around measurable outcomes, confidence, and learning gates. |
| Product strategy | [Strategy Red Team](skills/product-strategy/strategy-red-team/SKILL.md) | Stress-test a plan’s load-bearing assumptions and define cheap kill tests. |
| Planning | [Decision Brief Builder](skills/strategy/decision-brief-builder/SKILL.md) | Compare consequential choices and recommend an evidence-driven next step. |
| Planning | [Weekly Outcome Planner](skills/planning/weekly-outcome-planner/SKILL.md) | Build a realistic weekly plan with trade-offs, buffers, and fallback actions. |
| Execution | [Quarterly Outcome Setter](skills/product-execution/quarterly-outcome-setter/SKILL.md) | Draft measurable quarterly objectives and key results with baseline checks. |
| Execution | [Sprint Commitment Planner](skills/product-execution/sprint-commitment-planner/SKILL.md) | Plan sprint work against actual capacity, dependencies, and readiness. |
| Execution | [Launch Pre-mortem](skills/product-execution/launch-premortem/SKILL.md) | Rank plausible launch failure modes and define mitigations and triggers. |
| Build & review | [Design to Ship Reviewer](skills/design-development/design-to-ship-reviewer/SKILL.md) | Improve an interface and inspect the rendered result with browser evidence. |
| Finance | [Bank Reconciliation Reviewer](skills/accounting-finance/bank-reconciliation-reviewer/SKILL.md) | Compare bank and ledger exports; surface uncertain matches for human review. |
| NDT services | [NDT Timesheet Invoice Drafter](skills/ndt-inspection/ndt-timesheet-invoice-drafter/SKILL.md) | Check timesheets against a PO and draft an invoice for manpower, equipment, RT film, and consumables. |
| NDT services | [PO Rate Card Extractor](skills/ndt-inspection/po-rate-card-extractor/SKILL.md) | Extract chargeable rates and billing rules from a PO or sales order. |
| NDT services | [RT Film and Consumables Reconciler](skills/ndt-inspection/rt-film-consumables-reconciler/SKILL.md) | Reconcile film sheets and consumables to shot logs and decide what is chargeable. |
| NDT services | [PO Balance and Variation Checker](skills/ndt-inspection/po-balance-variation-checker/SKILL.md) | Check a draft against PO balance and validity; draft a variation request. |
| Documents | [Document to Next Steps](skills/document-to-next-steps/SKILL.md) | Extract stated actions and deadlines from supplied documents. |
| Communication | [Inbox to Action List](skills/inbox-to-action-list/SKILL.md) | Turn supplied messages into actions, dates, and draft replies. |
| Communication | [Meeting Prep and Follow-up](skills/meeting-prep-follow-up/SKILL.md) | Prepare an agenda and capture decisions, owners, and next steps. |
| Communication | [Write a Clear Reply](skills/write-a-clear-reply/SKILL.md) | Draft a natural reply using only supported facts. |
| Decisions | [Compare My Options](skills/compare-my-options/SKILL.md) | Compare options against user priorities and recommend a next step. |
| Research | [Buy with Confidence](skills/buy-with-confidence/SKILL.md) | Compare current products, prices, and trade-offs before purchase. |
| Planning | [Plan My Week](skills/plan-my-week/SKILL.md) | Turn commitments and available time into a weekly plan. |
| Travel | [Plan a Trip](skills/plan-a-trip/SKILL.md) | Build a sourced itinerary without booking anything. |
| Career | [Apply with Accuracy](skills/apply-with-accuracy/SKILL.md) | Tailor an application without inventing experience. |
| Learning | [Learn Something New](skills/learn-something-new/SKILL.md) | Get a clear lesson, example, and practice matched to your level. |
| Troubleshooting | [Troubleshoot Step by Step](skills/troubleshoot-step-by-step/SKILL.md) | Diagnose a problem safely, changing one meaningful variable at a time. |

## Install in your AI assistant

Every workflow is a folder containing `SKILL.md`. Install the **whole skill folder** (not just the Markdown file) so any future `scripts/`, `references/`, or `assets/` remain available. Use a project-level install to share with that project, or a user-level install for your own account. From the cloned collection, set `SKILL` to the chosen folder. For a project-level install in a different repository, set it to the full source path.

```sh
# Clone once, then enter the collection
git clone https://github.com/goutham-valugula/agent-skills.git
cd agent-skills
SKILL="$PWD/skills/analysis/decision-report-studio"
```

### Claude Code

```sh
# Available across your projects
mkdir -p ~/.claude/skills
cp -R "$SKILL" ~/.claude/skills/

# Or project-only: run from your project root
mkdir -p .claude/skills
cp -R "$SKILL" .claude/skills/
```

Start/reload Claude Code and invoke by its skill name, for example `/decision-report-studio`, or describe a matching task for automatic selection. See [Claude Code skills docs](https://code.claude.com/docs/en/skills).

### Codex CLI / IDE extension

```sh
# Project-level; run from your project root
mkdir -p .agents/skills
cp -R "$SKILL" .agents/skills/

# Or user-level, available across projects
mkdir -p ~/.agents/skills
cp -R "$SKILL" ~/.agents/skills/
```

In Codex, run `/skills` or type `$` to select a skill. Codex detects changes automatically; restart if it does not appear. See [OpenAI's skill guide](https://learn.chatgpt.com/docs/build-skills).

### Gemini CLI

Use the CLI installer from the repository root:

```sh
gemini skills install ./skills/analysis/decision-report-studio
```

Add `--scope workspace` for a project-only install. Then use `/skills list` and `/skills reload`. See [Gemini CLI Agent Skills docs](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/using-agent-skills.md).

### GitHub Copilot (VS Code, CLI, and coding agent)

For a repository-level skill shared with Copilot, place the folder under `.github/skills/`:

```sh
mkdir -p .github/skills
cp -R "$SKILL" .github/skills/
```

For a personal GitHub Copilot CLI skill, use `~/.copilot/skills/`:

```sh
mkdir -p ~/.copilot/skills
cp -R "$SKILL" ~/.copilot/skills/
```

Open a new Copilot chat/agent session and invoke the skill by name or describe its task. See [GitHub's skills guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) and [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) for host/version-specific directories and behavior.

### Cursor

```sh
# Project-level
mkdir -p .cursor/skills
cp -R "$SKILL" .cursor/skills/

# Or user-level
mkdir -p ~/.cursor/skills
cp -R "$SKILL" ~/.cursor/skills/
```

Open a fresh Agent chat and ask for the skill by name or describe its task. Check [Cursor's current skills docs](https://cursor.com/docs/skills) for version-specific behavior.

### Grok Code

The xAI `grok` coding CLI documents project skills under `.grok/skills/` and personal skills under `~/.grok/skills/`:

```sh
# Project-level
mkdir -p .grok/skills
cp -R "$SKILL" .grok/skills/

# Or user-level
mkdir -p ~/.grok/skills
cp -R "$SKILL" ~/.grok/skills/
```

Invoke it by its slash command, e.g. `/decision-report-studio`. This refers to the **Grok coding CLI** documented by xAI; do not assume the same folder-based installation works in the Grok mobile/web chat app. See [xAI's Grok skills guide](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/08-skills.md).

### ChatGPT and other assistants

- **ChatGPT desktop / Codex:** standalone local skills are supported in the desktop app and Codex. Install the folder in a supported local skills location, then select it from Skills or invoke with `@` in ChatGPT / `$` or `/skills` in Codex.
- **ChatGPT on the web or mobile:** the official path for reusable skills across Chat and Work is a **plugin that packages the skill**. A raw repository folder is not, by itself, an installable ChatGPT plugin. See [OpenAI's skill guide](https://learn.chatgpt.com/docs/build-skills).
- **Other products:** if the assistant supports the Agent Skills `SKILL.md` format, install the folder in the product's documented skills directory. Otherwise, attach or paste `SKILL.md` and ask the assistant to follow it for that conversation. This manual fallback does not create persistent skill discovery, tool access, or automatic invocation.

For other Agent Skills-compatible coding agents, use that product’s documented skill directory; support and features differ by version. For a chat product without native Agent Skills support, attach or paste the `SKILL.md` for that conversation. Review a skill before granting access to files or tools: skills provide instructions, not permissions or guaranteed results.

## How we build these AI workflows

- Start with a specific user job, not a trend or a broad “do everything” prompt.
- Prefer practical methods, checkable outputs, and visible proof of what was reviewed.
- Keep skills focused and portable; use product-specific steps only when they are verified.
- Treat repositories, forum posts, and star counts as discovery signals—not proof that a skill works.
- Mark drafts honestly and improve them from realistic use, evidence, and feedback.
- Do not copy another creator's prompts, assets, or code without checking permission and attribution.

See [research, evidence, and candidate workflows](RESEARCH.md) for how priorities are chosen and what still needs evaluation.

## Help improve the collection

Try a workflow on a real task and tell us what was useful, confusing, or missing. If an Agent Skill saves you time, **star the repository or share it** so others can find it. Please include the task context and expected result when suggesting an improvement; specific feedback is easier to act on than “make it better.”

Adding or editing a skill? Run `python scripts/validate.py` first. It checks frontmatter, folder names, trigger wording, cross-references, and README links.

## Trust, privacy, and license

Skills guide an AI assistant; they do not make it infallible. Check important dates, measurements, and claims against their sources. Never provide passwords, one-time codes, private keys, payment details, or unrelated private information to a skill.

The skills are workflows and drafts, not professional certification or a guarantee of results. Review each file's boundaries before use. Released under the [MIT License](LICENSE): you may use, copy, modify, and redistribute these skills, including commercially, provided the copyright and license notice stay with them. The license covers the text and scripts, not the accuracy of any result an assistant produces with them.

---

<p align="center"><sub>Pick a workflow. Give it to your AI agent. Get a clearer, more reviewable result.</sub></p>
