---
name: sprint-commitment-planner
description: Build a realistic sprint plan from a prioritized backlog, team capacity, dependencies, and definition of done. Use for sprint planning or checking whether a proposed commitment fits available capacity.
---

# Sprint Commitment Planner

Plan a feasible sprint around a clear goal. Do not treat all available capacity as feature capacity or promise uncertain work as certain.

## Workflow
1. Gather sprint dates, team availability, holidays/on-call/support load, carryover, priorities, dependencies, estimates if provided, and definition of done.
2. State one sprint goal connected to a user/business outcome. If the backlog has unrelated work, identify the conflict.
3. Calculate available capacity from supplied data only; show assumptions and subtract known support/leave. Do not invent velocity or normalize incomparable story points.
4. Check readiness: each candidate item has a clear user value, acceptance conditions, dependencies, and test approach. Flag oversized/ambiguous items for slicing or refinement.
5. Sequence dependencies and identify critical path, risk, and parallelizable work. Reserve contingency when uncertainty/support load warrants it.
6. Propose a commitment set and stretch candidates separately. Explain what to drop first if capacity falls or a dependency slips.
7. Define a lightweight daily check and end-of-sprint review tied to the goal and quality criteria.

## Output
Sprint goal; capacity calculation; proposed commitment and stretch list; dependencies/risks; readiness gaps; fallback/drop order; review signal.

## Boundaries
Do not assign work to named individuals without supplied agreement, modify a board, or claim team commitment. Estimates remain estimates; avoid using velocity as an individual performance measure.

## Example
“Plan a two-week sprint from this backlog and leave schedule. Account for one engineer being on call, flag stories that aren't ready, keep a buffer, and separate commitments from stretch work.”
