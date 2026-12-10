---
name: lean-product-brief
description: Create or critique a concise product brief that aligns a team on the user problem, evidence, outcome, first scope, success measures, and explicit non-goals. Use before implementation or when a feature request needs product framing.
---

# Lean Product Brief

Write the shortest brief that lets a team make a build/no-build/scope decision and begin the first useful slice. A brief is not a feature inventory or a promise that assumptions are true.

## Workflow

1. Read all supplied context and identify the decision the brief must enable. Research changeable market/technical facts when relevant; cite sources beside claims.
2. Define one primary user segment by shared job/problem, not a broad demographic. State the situation, friction, current workaround, and consequence. Keep direct evidence and assumptions separate.
3. Set one outcome and a small number of measurable indicators. Define baseline, target, time window, and measurement source when known. If missing, mark as a decision gap—do not invent targets.
4. State the value hypothesis: who needs what, what they do now, why that falls short, what outcome a first solution could improve, and what alternatives they may choose instead.
5. Describe the smallest coherent first version that tests the value hypothesis. Specify the core flow and must-have capabilities; separate later ideas. Explain why each must-have is necessary to test the outcome.
6. Add constraints: platform, integration, privacy/security, accessibility, operations, budget/time limits, and dependencies only when provided or verified.
7. Make non-goals explicit. List open questions, risks, and the fastest evidence-gathering step for each load-bearing unknown.
8. Review internal consistency: solution supports the user job; success measures reflect the intended outcome; scope can produce interpretable evidence; no unsupported claims remain.

## Default brief

1. **Decision / summary** (what decision this brief supports)
2. **User and problem** (segment, job, situation, evidence)
3. **Desired outcome and measure** (baseline/target/window or explicit unknown)
4. **Value hypothesis and alternatives**
5. **First-slice experience** (core flow and must-haves)
6. **Non-goals and constraints**
7. **Assumptions, risks, and open questions**
8. **Validation and release signal** (test, owner if known, decision rule)

Keep it lean by default; omit empty sections instead of filling them with “TBD.” Use plain language. Make a longer requirements spec only when requested or necessary to resolve real implementation ambiguity.

## Critique mode

Lead with blocking gaps, contradictions, and unsupported assumptions. Then identify what can be cut without weakening the decision. Do not rewrite the whole brief unless asked.

## Boundaries

Never invent customer evidence, stakeholder agreement, commitments, dates, or success numbers. A proposed owner, target, or timeline must be labeled proposed. Don't imply approval or begin implementation unless the user requests it.

## Example

“Turn these support notes and product idea into a one-page brief. Clarify the user problem, distinguish evidence from assumptions, propose a measurable first-slice outcome, and list what we should not build yet.”

## Output shape

A short illustrative sample is in [references/example-output.md](references/example-output.md). Match its structure, not its content; every name and figure in it is fictional.
