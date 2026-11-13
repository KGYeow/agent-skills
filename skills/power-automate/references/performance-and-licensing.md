# Performance, Limits and Licensing

Power Automate limits, throttling values, licensing rules and plan names change frequently and
vary by tenant and licence. Treat numbers below as **orientation, not guarantees**. Tell the user
to verify against current Microsoft documentation ("Limits and configuration in Power Automate",
"Power Platform requests limits and allocations", and licensing guides) before relying on them
for design, cost or compliance decisions. Label such statements **Proposed** or "to be verified".

## Performance principles
1. **Do less:** filter early, fetch less, call fewer APIs.
2. **Do it server-side:** push filtering, sorting and top-N to the data source rather than loading everything and filtering in the flow.
3. **Do it in bulk:** one action over an array beats a loop of single actions.
4. **Do it in parallel carefully:** concurrency helps throughput but risks throttling and race conditions.
5. **Measure:** use run history durations and counts before optimising.

## Triggers
- **Trigger conditions** (trigger Settings > Trigger conditions) stop runs from starting at all when an expression is false, saving runs and API calls. Example: `@equals(triggerOutputs()?['body/Status/Value'], 'Approved')`. Prefer these over a first-step Condition + Terminate.
- **Polling triggers** (most "When an item is created/modified") check on an interval that depends on plan and connector; they are not instant. Prefer webhook/instant triggers (for example Dataverse, Teams, HTTP request, Power Apps/instant buttons) when latency matters. Do not poll unnecessarily often with Recurrence.
- **Split On** for triggers that return arrays creates one run per item; it affects concurrency and licensing counts. Disable if you want to process the batch in one run.
- **Trigger concurrency control:** limits parallel runs from one flow (for example set to 1 to process in order or to avoid duplicates; note enabling it is irreversible for the flow in some cases: verify before turning it on).
- Choose recurrence (schedule) flows for batch jobs and use the time zone setting deliberately; stagger schedules to avoid collisions at the top of the hour.
- Avoid triggers that fire on changes made by the same flow (see loop prevention in `error-handling-and-resilience.md`).

## Querying data efficiently
- **Filter at the source:** SharePoint **Get items** `Filter Query` (OData: `Status eq 'Open' and Modified ge '2025-01-01T00:00:00Z'`), `Order By`, `Top Count`; Dataverse **List rows** `Filter rows`, `Select columns`, `Row count`, `Expand Query`; SQL **Get rows (V2)** filter/top or a stored procedure; Excel **List rows present in a table** filter (but prefer a proper data store for large data).
- **Select only needed columns** where the connector supports it (for example Dataverse `Select columns`); this reduces payload and run time.
- **Indexed columns** matter for SharePoint filters on large lists (the list view threshold of 5,000 items applies to queries on non-indexed columns). Filtering on non-indexed fields in large lists can fail or be slow.
- **Pagination:** connectors return a limited first page (often 100 items by default). Turn on **Pagination** and set an explicit **Threshold** (maximum items) only when you need more; do not set it unbounded "just in case". Consider processing in pages/chunks.
- **Top Count** and OData `$top` limit results; combine with ordering to process the newest/oldest N.
- Avoid **Get items** followed by a **Filter array** on large lists when an OData filter would do. Use Filter array for conditions the source cannot express.
- Use **Get item/Get row by ID** instead of listing and filtering when the key is known.
- Avoid repeated lookups of the same reference data inside loops: fetch once before the loop and look up from the array/object.
- Delegation-like concerns (Power Apps) do not apply directly in flows, but analogous limits (row limits, query timeouts) do.

## Loops, concurrency and batching
- **Apply to each** runs sequentially by default; in Settings enable **Concurrency control** and set a **Degree of parallelism** (documented range up to 50) to run iterations in parallel. Use only when iterations are independent: no shared variable writes, no ordering requirements, and the downstream service can cope. Higher parallelism increases throttling (429) risk.
- Avoid nested loops. Replace with Filter array/Select/lookup structures (see `expressions-and-data-handling.md`).
- Apply to each has item limits per run (documented values differ by licence tier, for example thousands to 100,000 items). For bigger sets, filter, page, chunk, or move processing to a more suitable service.
- **Do until** is bounded by count and timeout; avoid tight polling loops; add **Delay** between checks.
- **Batch operations:** use connector batch/bulk actions where available (for example Dataverse **Perform an unbound action** / `ExecuteMultiple`-style batch via HTTP/Web API, SharePoint batch via HTTP with `$batch`, SQL set-based statements or stored procedures) rather than one call per item, if the connector supports it. This is an advanced option: weigh against readability and maintainability.
- **Chunking:** `chunk(array, size)` to process large arrays in parts; run child flows per chunk if needed.
- **Child flows** can parallelise independent work and keep each run within limits, but add complexity, licensing considerations and the 'call depth' limits (verify).
- **Delays:** Delay and Delay until are cheap in actions but extend run duration; maximum run duration is limited (about 30 days).

## Reducing action count and runtime
- Use **Compose** or direct expressions instead of extra variables and Set variable actions.
- Remove unused actions (disabled/commented clutter); every action in the path costs time.
- Avoid duplicate API calls (re-fetching the same item).
- Parse once, reuse many times.
- Put heavy, rarely needed logic behind a condition.
- Keep flows within platform limits for actions per flow (documented at around 500), nesting depth, and expression length; split into child flows or multiple flows when exceeding.
- Respect payload size limits (message size, expression output size, file size per connector). For large files use the connector's content-handling guidance, streaming where available, or direct links instead of passing bytes through many actions.

## Throttling and API limits
- Connectors and services throttle requests (HTTP 429). Limits differ by connector (for example per-connection request caps per minute or per day) and by the service backend (SharePoint, Dataverse, Exchange, Graph have their own limits).
- **Power Platform requests** (API calls from actions) are counted per user/flow per 24 hours against entitlement based on licence; exceeding it leads to throttling or slowed performance. Actions, including those in loops, count. Heavy loops can consume quotas quickly.
- Mitigations: reduce actions and loops, filter server-side, batch, stagger schedules, lower concurrency, use exponential retry and `Retry-After`, spread work across time, use dedicated service accounts only where licence and policy permit (do not use multiple accounts merely to bypass limits).
- Monitor 429 patterns in run history and the admin analytics.
- For very high volumes (thousands of items per minute, long-running complex processing), consider whether an alternative is more suitable: Azure Logic Apps, Azure Functions, Azure Data Factory, Dataverse plug-ins, or database-side processing; state the trade-offs (cost model, governance, skills) rather than defaulting to either.

## Licensing and connector classification
- **Standard connectors** (for example SharePoint, Outlook, Teams, OneDrive, Approvals, Forms, Planner, Excel Online (Business), Notifications, Control actions) are generally included with Microsoft 365 licences for flows in that context. **Premium connectors** (for example HTTP, Dataverse (in many cases), SQL Server, Azure services, many third-party connectors, custom connectors) generally need a Power Automate Premium (per user) or per-flow/process licence for the people or flows using them. **Custom connectors** and the **HTTP** action are premium. Connector classification and entitlement change; verify per connector in the current documentation or the connector reference page.
- Licence models (names change; verify): per-user plans, per-flow/process plans for flows used by many users, attended and unattended RPA add-ons for desktop flows, pay-as-you-go via Azure subscription, and Microsoft 365 "seeded" rights (limited to standard connectors, and to flows triggered from or running within Microsoft 365 apps, with Dataverse for Teams limits). Dataverse capacity and AI Builder credits are separate.
- **Who needs the licence** depends on the model: for a per-user licence, the user running/owning the flow; for per-flow, the flow itself. Flows that use premium features without proper licensing can be blocked or flagged for compliance.
- **Connection ownership matters:** a flow using a person's connection runs with that person's permissions and counts their requests; if that person leaves or their password/licence changes, the flow breaks. Prefer service accounts or connection references in a solution (see `flow-architecture-and-alm.md`) for production, in line with organisational policy.
- **DLP (Data Loss Prevention) policies** classify connectors as Business, Non-business or Blocked and restrict combining them; a flow can be suspended if a policy changes. Check the target environment's DLP before designing around a connector.
- **Environment type** affects capabilities: default environment, sandbox, production, developer, Dataverse for Teams (limited), Managed Environments (additional governance).
- Estimate cost drivers when designing: premium connector usage, number of flows/users, request volume, Dataverse storage, RPA, AI features.
- Always present licensing statements as guidance subject to verification. Do not state definitively that a given user "has" or "does not have" the right licence from assumptions; ask the user to confirm with their administrator.

## Performance review procedure for an existing flow
1. Identify the slow or throttled runs (run history durations, failed or retried actions, 429s).
2. Find the longest actions and loops; count the iterations and the API calls per run.
3. Check trigger configuration: conditions, polling interval, Split On, concurrency.
4. Check data queries: filtered at source? columns selected? paging bounded? indexed fields?
5. Replace loops with Select/Filter/lookup where possible; remove redundant actions and variables.
6. Evaluate concurrency settings and race conditions.
7. Check retry/timeout settings and throttling mitigation.
8. Estimate request volume against entitlements and connector limits.
9. Recommend changes in priority order, labelled **Verified** (documented behaviour) or **Proposed** (to test), with expected impact.
10. Re-measure after changes.

## Checklist
Trigger conditions in place? Polling vs instant trigger justified? Source-side filtering, top count and column selection? Pagination bounded? No nested loops or per-item API calls where bulk is possible? Concurrency set deliberately and safe? Variables minimal? Retry/timeout set? Limits (actions, items, size, duration) respected? Premium connectors and licence assumptions flagged for verification? DLP and connection ownership considered?
