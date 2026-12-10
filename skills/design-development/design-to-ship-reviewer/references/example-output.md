# Example output: design handoff

Illustrative only. Every name and detail is fictional. Match the structure, not the content.

## Goal and design direction

Make "Create invoice" the obvious primary action on the small-business dashboard. Direction: keep the existing type and colour tokens, raise one clear call to action, and reduce competing buttons.

## Changes

- Dashboard header: one primary button, secondary actions moved into a menu.
- Empty state for "Recent invoices" with a single next step.
- Added loading and error states to the invoice list.

## Checks performed

- Opened `/dashboard` in the browser at 390 px and 1280 px wide.
- Keyboard: tab order reaches the primary button first; focus ring visible on all controls.
- Clicked through create, loading and error states.
- Console: no errors. Network: no failed requests.

## Remaining gaps

- Not checked: screen-reader output, and Safari.
- No reference frame was supplied, so no visual comparison was made.
- Colour contrast was checked by eye only; no tool was run. This is not an accessibility certification.

## Evidence

Screenshots: `dashboard-390.png`, `dashboard-1280.png` (attached). Preview link: not available in this environment.
