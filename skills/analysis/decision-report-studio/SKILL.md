---
name: decision-report-studio
description: Turn supplied business or operational data into a polished, decision-ready report with reconciled metrics, meaningful comparisons, visual summaries, risks, and prioritized actions. Use for quarterly performance packs, management reports, KPI reviews, location or client scorecards, and similar analysis.
---

# Decision Report Studio

Create a report that helps a named audience make a decision—not merely a collection of charts. Aim for a clear hierarchy: a strong cover, executive summary, contextual comparisons, segment scorecards, concise insight cards, and an action plan. If the user supplies a reference report, reproduce its information architecture only; never reuse confidential names, figures, wording, or branded artwork from it.

## 1. Establish the reporting contract

- Identify audience, decision/use, reporting period, currency/unit, source files, and desired format (memo, slides, spreadsheet, or PDF). Use a reasonable labeled assumption for non-blocking gaps; ask only when ambiguity would change the analysis.
- Inventory every supplied source and its date range, granularity, units, and relevant filters. Do not imply access to systems or data not supplied or actually queried.
- Separate actuals, forecasts, targets, estimates, and unknowns. Preserve source labels and definitions.
- Treat confidential or personal data as sensitive. Analyze only what is needed; do not upload it elsewhere without explicit user direction.

## 2. Validate before interpreting

- Inspect schemas, row counts, date coverage, missing values, duplicates, units, and category labels. State material exclusions and transformations.
- Recalculate key totals from source rows where feasible. Reconcile subtotals to grand totals and report discrepancies rather than silently correcting them.
- Compute comparisons only on like-for-like periods and definitions. Label QoQ, YoY, target variance, and partial-period comparisons explicitly; account for exceptional periods or seasonality when known.
- For every important metric, show numerator/denominator or formula where ambiguity is possible. Distinguish percentage-point change from percent change.
- Never fabricate data, fill gaps as facts, infer causation from correlation, or imply that a metric proves operational quality by itself.

## 3. Find decision-relevant signals

- Rank findings by impact, confidence, urgency, and actionability. Pair each claim with the values and source slice that support it.
- Look for mix/concentration, margin vs volume, outliers, deteriorating segments, billing/collection quality, and changes hidden by aggregate totals when relevant to available data.
- Compare segments using both absolute contribution and rate/quality measures; avoid ranking tiny samples without a sample-size caveat.
- For each insight state: **what changed**, **compared with what**, **why it may matter**, **confidence/limitation**, and **the next check or action**.
- Offer plausible explanations as hypotheses, not established causes. Include what evidence would confirm or disprove them.

## 4. Build the report

Adapt to the data; omit sections that cannot be supported. A useful default order is:

1. **Cover:** report title, period, entity/scope, prepared date, source basis, and 3–5 headline KPIs.
2. **Executive summary:** 3–6 takeaways, one clear overall assessment, and the most important decision required.
3. **At-a-glance scorecard:** current value, comparison, direction/status, and concise interpretation. Show definitions and units.
4. **Context:** comparable periods, targets, baselines, or exceptional events that change interpretation.
5. **Drivers and segments:** monthly/quarterly trend and relevant location, product, client, or team breakdowns; include concentration and contribution where meaningful.
6. **Risks and exceptions:** weak areas, overdue/unbilled amounts, data gaps, concentration, and watch items, with severity tied to evidence.
7. **Recommendations and action plan:** ranked action, rationale, owner only if known, suggested timing only if justified, and a measurable follow-up signal.
8. **Method and data notes:** sources, definitions, formulas, exclusions, assumptions, and known limitations.

Design for scanning: strong page hierarchy, readable labels, restrained palette, consistent status colors, accessible contrast, and charts with units and periods. Choose chart type to fit the question (trend=line, ranking=bar, composition=stacked bar or table; use pie/donut only for a small set of parts of a whole). Avoid decorative charts, 3D, truncated axes that exaggerate differences, and unsupported precision. Put tables alongside charts when exact values matter.

## 5. Recommendations must be executable

- Tie each recommendation to a specific finding and confidence level.
- Prefer a small prioritized set over generic advice. Separate immediate containment/checks from longer-term opportunities.
- Provide an owner or due date only when supplied; otherwise label as proposed, not agreed.
- Include a leading measure to monitor and a review point where the input supports it.
- For consequential financial, legal, staffing, or customer decisions, frame analysis as decision support and leave approval to the responsible human.

## 6. Quality check and handoff

Before delivery, verify:

- Headlines agree with the detailed tables; totals, units, dates, signs, and percentages are consistent.
- Every chart has a clear title, period, units, labels, and source; no visual implies more certainty than the data.
- Each executive claim can be traced to data and each action to a finding.
- The report distinguishes fact, calculation, interpretation, and hypothesis.
- Limitations are prominent enough that a busy reader will not mistake incomplete evidence for certainty.

Deliver the requested artifact if tools support it. Otherwise provide a structured report draft and explicitly say which visual/artifact checks were not possible. Do not claim a PDF, deck, or chart was created unless it exists and was inspected.

## Example

“Use these quarterly sales and cost exports to make a management report. Compare with the prior quarter and same quarter last year, show location and client concentration, flag data limitations, and finish with three evidence-linked actions. Do not alter the source files.”

## Output shape

A short illustrative sample is in [references/example-output.md](references/example-output.md). Match its structure, not its content; every name and figure in it is fictional.
