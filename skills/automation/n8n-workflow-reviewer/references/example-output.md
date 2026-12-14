# Example output (fictional)

Reviewed 2 workflows. Findings: 3 high, 2 medium, 3 low, 1 info.

| Severity | Workflow | Node | Check | Detail | Suggested fix |
|---|---|---|---|---|---|
| high | Lead intake | Webhook | unauthenticated-webhook | Webhook path 'leads' accepts requests without authentication | Set Header Auth, or verify the form provider's signature in the next node |
| high | Lead intake | Call CRM | hardcoded-secret | Literal 'X-Api-Key' header (plai…56) | Use Header Auth credentials; rotate the key |
| high | Lead intake | Enrich | risky-code | Code uses 'child_process' | Remove; use an HTTP Request node instead |
| medium | Lead intake | (workflow) | no-error-workflow | No error workflow is set | Point to the shared "Alert IT" error workflow |
| medium | Invoice reminder | (workflow) | pinned-data-in-export | Export carries pinned data for 1 node | Unpin real customer data and re-export |
| low | Invoice reminder | Send to API | no-retry | Retry On Fail is off | 3 tries, 5 s wait |
| low | Invoice reminder | Send to API | no-timeout | No explicit timeout | 15 s |
| low | Lead intake | Old test | orphan-node | Node has no connections | Delete it |
| info | Invoice reminder | Mark sent | errors-continue | On Error is 'continueErrorOutput' | Error branch is handled; no change |

**Context:** the lead-intake webhook is public because the website form posts to it. Adding a shared header secret in the form's server-side handler closes it without changing the form.

**Fix order:** rotate the CRM API key today; add webhook auth; remove the child_process code; add the error workflow; then the low items.
