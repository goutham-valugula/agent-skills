---
name: launch-premortem
description: Run a practical pre-mortem on a product launch or major release, ranking plausible failure modes and assigning evidence-based mitigations, owners, and decision gates. Use before launch or when readiness feels uncertain.
---

# Launch Pre-mortem

Imagine the launch went badly, then work backward to identify preventable causes. This is a planning exercise, not a prediction or blame session.

## Workflow
1. Review the launch plan, target users, product scope, date/window, success measures, dependencies, support model, and known evidence. State important gaps.
2. Set the failure scenario and horizon (e.g. six weeks after launch); do not assume failure is inevitable.
3. Generate specific failure modes across user value/adoption, product quality, reliability/security/privacy, operations/support, distribution, economics, legal/compliance, and dependencies as relevant.
4. For each risk state the causal path, evidence, likelihood band with rationale, impact, detection time, and who is affected. Separate evidence-backed risks from speculative concerns.
5. Identify silent assumptions and disconfirming evidence. Include plausible success scenarios and risks that are manageable rather than launch-blocking.
6. Prioritize by impact, likelihood, detectability/time-to-recover, and mitigation cost. Keep the list focused; avoid pseudo-quantitative precision.
7. For top risks define mitigation or contingency, trigger/threshold, owner only if known, decision date only if supplied, and whether it blocks launch, can be monitored, or is accepted.
8. Conclude with readiness recommendation, confidence, unresolved blockers, and evidence that would change the decision.

## Output
Scenario; top ranked risks (cause, evidence, impact, likelihood rationale, trigger); mitigations/contingencies; blockers vs monitor/accept; positive evidence; readiness recommendation and unknowns.

## Boundaries
Do not claim a release is safe or ready from a checklist alone. Do not assign owners, approve launch, change systems, or communicate externally without authorization. For security, privacy, regulatory, and safety risks, recommend qualified review where needed.

## Example
“Run a pre-mortem for this beta launching in three weeks. Cover adoption, reliability, support load, privacy, and rollout dependencies. Rank the risks, state observable triggers, and distinguish true launch blockers from manageable follow-ups.”
