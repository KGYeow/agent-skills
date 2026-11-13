# Error Handling and Resilience

Every production flow needs a plan for failure: what can fail, how it is detected, who is told,
and whether it can be safely retried. Limits and defaults here can change; verify against current
Microsoft documentation when precision matters, and label uncertain claims **Proposed**.

## How failure works in a flow
- Each action ends as **Succeeded, Failed, Skipped or TimedOut**. By default, an action runs only if the previous action **succeeded**. If one fails, the following actions are **Skipped** and the flow run is marked **Failed**.
- **Configure run after** lets an action run when the previous action `is successful`, `has failed`, `is skipped` or `has timed out` (any combination).
- A **handled** failure (a catch scope that runs) can leave the overall run showing **Succeeded** unless you explicitly end it as failed. Use **Terminate** with status **Failed** (with error code and message) in the catch path when the failure must be visible in run history and monitoring.

## Scope-based try / catch / finally (recommended pattern)
```
Scope: Try              <- the main work (actions grouped inside)
Scope: Catch            <- Configure run after: Try "has failed", "has timed out"
Scope: Finally          <- Configure run after: Catch "is successful", "has failed", "is skipped" (optional cleanup/log)
```
- Group related actions into a **Scope** named by purpose (for example `Try Process Requests`, `Catch Process Requests`; follow `naming-conventions.md`, which allows no hyphens, and use a consistent prefix pattern if the project has one).
- A scope's status is `Failed` if any inner action failed, so a single run-after on the scope covers everything inside.
- **Terminate cannot be placed inside Apply to each (Foreach) or Do until loops** (documented in the workflow actions reference). Record per-item failures and call Terminate after the loop, in the catch scope.
- Use `result('Try_Scope_Name')` in the catch scope: it returns an array with the results of the actions in the scope. Filter for failures with **Filter array** where `item()?['status']` is `Failed` (also `TimedOut`) to get the error details (`error/code`, `error/message`, action name).
- Keep catch logic simple and robust: failures inside the catch scope are hard to diagnose and can hide the original error. Avoid complex expressions there; use `coalesce` and `?`.
- Nested scopes: error handling inside loops needs its own try/catch if one bad item must not stop the rest; otherwise a failure inside **Apply to each** stops that iteration chain (subsequent iterations still run if concurrency allows, but the run ends as failed).
- For per-item resilience, process each item in a scope (or child flow), record the failure for that item, and continue.

## What to do in the catch path
Choose according to the business impact:
1. **Log:** write a structured record (flow name, run ID/URL, trigger item ID, failing action name, error message, timestamp) to a list, table or Dataverse log. Include a correlation ID to join records across flows.
2. **Notify:** email or Teams message to the owning group (not an individual's mailbox), with a link to the run and enough context to act. Avoid alert floods: de-duplicate, batch, or throttle repeated failures. Never include secrets or sensitive personal data in alerts.
3. **Compensate:** undo or reverse partial work where practical (delete a created item, reset a status, release a lock), or mark the record "needs attention".
4. **Terminate** as Failed (or Succeeded for expected, handled conditions) with a meaningful code and message.
5. **Retry later:** queue the item (status column, retry counter, queue list/table) for a scheduled reprocessing flow rather than looping endlessly.

Run URL (Proposed pattern; verify in the target environment):
`https://make.powerautomate.com/environments/@{workflow()?['tags']?['environmentName']}/flows/@{workflow()?['name']}/runs/@{workflow()?['run']?['name']}`

## Retry policies and timeouts
- Many actions (HTTP, connectors) have a default **retry policy** (typically exponential, several attempts) for transient failures such as timeouts, 408, 429 and 5xx responses. Set deliberately in action **Settings > Retry policy**: `Default`, `None`, `Fixed interval`, `Exponential interval`.
  - Use **None** for non-idempotent operations that must not run twice (sending payments, creating records without a duplicate check).
  - Use **Exponential** for calls to rate-limited services; `Fixed` for predictable short waits.
- Do not retry failures that will never succeed (400 validation, 401/403 authorisation, 404 missing items); handle them as business or configuration errors.
- Honour `Retry-After` headers for 429 responses when using the HTTP connector (a Delay action with that value, or a controlled retry loop).
- **Timeouts:** set **Timeout** (ISO 8601 duration, for example `PT30S`, `PT1H`) in action settings where an operation could hang (HTTP calls, approvals, Do until). Check documented maximums: an HTTP action times out after a fixed limit (about 2 minutes for synchronous calls; asynchronous patterns exist), approvals wait up to a long default, and overall flow runs and delays are limited (about 30 days). Verify current limits.
- **Do until** loops: always set both a **count** limit and a **timeout** and design an exit condition; defaults are limited (count 60, timeout PT1H). Check for exit conditions that can never be true.
- Avoid unbounded polling; prefer triggers or webhooks. If polling is necessary, use a reasonable interval and a maximum duration.

## Idempotency and duplicate prevention
Retries, resubmits and re-triggers happen. Design so a repeated run does no harm:
- Use a **unique key** (item ID, email message ID, request GUID) and check before creating (`Get items` with filter, or upsert patterns / alternate keys in Dataverse).
- Store a **processed flag/status** on the source record, and filter on it in the trigger condition or the query.
- Update by key rather than "create" where possible.
- For external calls, send an **idempotency key** header when the API supports it.
- Prevent trigger loops: a flow that updates the same item/file that triggers it can retrigger itself. Mitigate with **trigger conditions** (for example only when a status is a certain value or `Modified By` is not the flow's account) and by setting a "processed" marker in the same update.
- Control concurrency (see `performance-and-licensing.md`): concurrent runs can double-process the same item unless protected by status checks or limiting trigger concurrency to 1.

## Specific failure scenarios
| Scenario | Guidance |
|---|---|
| **Connector throttling (429)** | Retry policy with exponential back-off, reduce concurrency, batch requests, spread schedules, reduce API calls |
| **Transient service errors (5xx, timeouts)** | Default/exponential retry; catch and queue for later if persistent |
| **Authorisation failures (401/403, expired or broken connections)** | Do not retry; alert the owning team; use service accounts/connection references rather than personal connections; monitor "connection error" flow status |
| **Item deleted / not found (404)** | Treat as a handled condition; skip or log |
| **Invalid or unexpected data** | Validate early (Condition / Filter / `empty`), reject or route to a review list with a reason; avoid failing the entire batch |
| **Missing or changed schema (renamed column, changed type)** | Null-safe expressions, Parse JSON with tolerant schema, run monitoring after changes |
| **Approval no response** | Set a timeout on the approval; escalate or default action; handle `Outcome` values for all branches |
| **Partial completion in loops** | Record per-item results; continue; summarise at the end |
| **Large data / action limits exceeded** | Filter/paginate, chunk with `chunk()`, split into child flows |
| **External API down** | Retry with back-off, circuit-breaker style flag (a status record) to stop hammering, alert |
| **Flow suspended or turned off by the platform** | Monitor flow status; repeated failures, expired licences, or disabled connections can suspend a flow; alert owners |
| **Long-running flows** | Use asynchronous patterns (callback or polling with limits); respect the maximum run duration |

## Human-facing and security aspects
- Error messages shown to end users should be actionable and free of internal detail; send technical detail to the log/owners.
- **Secure inputs/outputs** (action Settings) to hide sensitive values from run history; apply to actions handling tokens, passwords, personal data. Limit who can view run history.
- Do not write secrets or personal data into logs, emails or Compose outputs.
- Use environment variables of type Secret or an Azure Key Vault reference for secrets.

## Monitoring and troubleshooting
- Use **run history** (inspect inputs/outputs of each action, the first failed action, and Configure run after results), **flow analytics**, and the **Power Platform admin center** / **Automation center** / **Monitor** for cloud flows where available.
- Consider organisation-wide monitoring via the CoE Starter Kit or Azure Monitor / Application Insights / Log Analytics (for solution-aware flows via Dataverse telemetry or Logic Apps), if available.
- Ensure failure notifications reach a shared mailbox/Teams channel, and name a flow owner and backup owner.
- Document known failure modes, how to resubmit a failed item (the **Resubmit** option re-runs with the original trigger inputs; beware side effects), and the escalation path in the flow documentation (section 4 of the template).
- After changes, test failure paths deliberately (force a failing action, a 404, a throttle) as well as the happy path.

## Design checklist
- Main logic in a Try scope; Catch scope with run-after for `has failed` and `has timed out`.
- Failures visible (Terminate as Failed or alert) and not silently swallowed.
- Alerts go to a team destination, contain run link and context, exclude secrets.
- Retry policy and timeout set deliberately per risky action; no retries for non-idempotent operations unless protected.
- Do until has count and timeout limits.
- Idempotency/duplicate checks and loop-prevention conditions in place.
- Per-item failure isolation for batch processing.
- Secure inputs/outputs on sensitive actions.
- Monitoring and ownership defined; failure paths tested.
