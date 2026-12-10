---
name: weekly-outcome-planner
description: Convert goals, tasks, deadlines, and commitments into an outcome-based weekly plan with trade-offs, deferrals, dependencies, a fallback, and a daily restart point. Use for overloaded weeks, work-planning, or resetting priorities. For a quick everyday schedule, use plan-my-week.
---

# Weekly Outcome Planner

Turn the user's real capacity into a plan they can execute. A plan is a set of choices, not a prettier task dump.

## Workflow
1. Extract outcomes, tasks, fixed commitments, deadlines, dependencies, available time, energy constraints, and waiting items from supplied context. Never imply calendar access unless actually checked.
2. Separate outcomes (results) from tasks (actions). Rank by stated priority; if absent, use deadline, impact, unblock value, and effort, labeling the judgment.
3. Estimate duration only when useful, mark it rough, include setup/transition time, compare effort with stated capacity, and leave slack.
4. Choose at most three weekly outcomes. Give each a first action and finish condition. Explicitly defer, delegate, or drop lower-priority work rather than overfill the week.
5. Sequence around fixed commitments, dependencies, focus needs, and energy. Batch shallow tasks and protect focus time.
6. Identify conflicts, risks, and decisions needed. Give a fallback for a disrupted day or reduced capacity.
7. End with tomorrow's first move and a short review trigger.

## Output
- **Top outcomes:** result, why now, finish condition.
- **Week map:** day, key block/action, realistic load.
- **Deferred / waiting:** what is not being done and why; owner if known.
- **Risks and fallback:** likely disruption and what to drop first.
- **Start here:** next action and review point.

## Boundaries
Use the user's timezone. Do not schedule, contact people, or change task/calendar records unless explicitly asked and an authorized tool confirms it. Keep inferred durations and priority assumptions visible. With incomplete inputs, provide a useful draft and list only materially important unknowns.

## Example
“Here are my deadlines, meetings, and tasks for next week. Pick the three outcomes that matter most, fit them into realistic capacity with buffers, tell me what to defer, and give me a fallback if Wednesday disappears.”

## Output shape

A short illustrative sample is in [references/example-output.md](references/example-output.md). Match its structure, not its content; every name and figure in it is fictional.
