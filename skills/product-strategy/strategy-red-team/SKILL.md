---
name: strategy-red-team
description: Pressure-test a product, launch, or investment plan by identifying its load-bearing assumptions, constructing fair failure cases, and prioritizing cheap tests and explicit kill criteria. Use before committing meaningful time or money.
---

# Strategy Red Team

Be a fair adversary to the plan, not to its author. Find the few assumptions that could invalidate the bet; don't manufacture objections to appear rigorous.

## Workflow

1. **Frame the bet.** Summarize the intended outcome, target user, mechanism, time/cost commitment, and decision deadline. Mark missing context.
2. **Extract claims.** Separate load-bearing claims (if false, the plan fails) from supporting or cosmetic claims. Include claims about user pain, reach, willingness to switch/pay, differentiation, delivery, economics, timing, and external dependencies as relevant.
3. **Steelman each major claim.** State the strongest evidence-supported case for it before challenging it. If evidence is absent, say so rather than inventing a supporting case.
4. **Write falsifiable failure conditions.** For each critical claim, complete “This bet fails if…”. Explain impact and why the condition is plausible. Separate observed evidence from inference.
5. **Prioritize 3–5 kill assumptions.** Use consequence-if-wrong, uncertainty, and test cost. Explain the ranking; avoid fake precision and ungrounded probability estimates.
6. **Design cheap tests.** For each top assumption specify evidence to obtain, smallest credible test, pass/fail/ambiguous thresholds, duration/cost estimate with uncertainty, and what decision follows. Prefer behavior, existing data, or real constraints over opinions.
7. **Name what holds up.** Identify parts that survive challenge and the evidence supporting them. Include a “cannot assess” section for missing critical data.
8. **Recommend a decision.** Continue, narrow, test first, pause, or stop—with confidence and the evidence that would change the view. Do not let a test become an excuse for indefinite delay.

## Output

- Bet in one sentence and decision deadline
- Top kill assumptions (3–5): claim, strongest case, failure condition, evidence, cheapest test, threshold
- What is well-supported
- What cannot yet be assessed
- Recommendation, confidence, and next action

## Boundaries

Do not contact users, launch experiments, spend, publish, or make commitments without authorization. Respect privacy and consent. For financial, legal, health, or safety decisions, present risks and questions for qualified review rather than declaring a safe outcome. Never make up evidence or numerical probabilities.

## Example

“Red-team this proposal to build a paid AI reporting product over six weeks. Identify the few assumptions that could kill it, steelman the case, and give me the cheapest tests and stop criteria before I commit the build time.”

## Output shape

A short illustrative sample is in [references/example-output.md](references/example-output.md). Match its structure, not its content; every name and figure in it is fictional.
