# Flow Architecture, Design Principles and Application Lifecycle Management (ALM)

Covers decisions made before and around building a flow: which kind of flow, how to structure it,
how to package and promote it, and how to keep it supportable. Platform features, UI labels and
names change; verify current names and behaviour before giving click-path instructions, and label
uncertain items **Proposed**.

## Design principles
1. **Simplest design that meets the requirement.** Prefer built-in actions and standard connectors; avoid custom code and custom connectors without a reason.
2. **Right tool for the job.** Power Automate suits integration and workflow across Microsoft 365 and connected services at moderate scale. Consider alternatives when requirements exceed it: very high volume or low latency, complex transactions, heavy data transformation (database/ETL tools), long-running orchestration with complex state (Azure Logic Apps, Durable Functions), or logic better placed in the application or database. Say so honestly, with trade-offs.
3. **Trigger precisely.** Fire only when needed (trigger conditions, filtered triggers). Prefer instant/webhook triggers to polling when latency matters.
4. **Idempotent and repeatable.** A re-run, resubmit or duplicate trigger should not corrupt data (see `error-handling-and-resilience.md`).
5. **Fail visibly and recoverably.** Handle errors, alert owners, log with a correlation ID.
6. **Small, named, reusable units.** Scopes for grouping; child flows for repeated or independent logic; avoid copy-pasted blocks.
7. **Configuration outside logic.** URLs, list names, email groups, thresholds in environment variables/parameters, not scattered through actions.
8. **Least privilege.** Connections and service accounts with only the access required; secure inputs/outputs for sensitive data.
9. **Operable.** Named owner and backup owner, monitoring, documentation, tested failure paths.
10. **Governance-aware.** Respect DLP, environment strategy and organisation approval processes.
11. **Business logic clarity.** Make the intent visible in names, scopes, and comments; the flow should read as a process description.

## Choosing the flow type
| Type | Use when | Notes |
|---|---|---|
| **Automated cloud flow** (event trigger) | React to an event: item created/modified, email received, Dataverse row change, file added | Polling vs webhook varies by connector; use trigger conditions |
| **Instant cloud flow** (manual / button / from Power Apps / HTTP request) | User- or app-initiated action, API-like invocation | HTTP request trigger is premium; secure the URL/shared access signature and consider authentication |
| **Scheduled cloud flow** (Recurrence) | Batch jobs, periodic reports, cleanup, reminders | Set time zone; handle missed/overlapping runs; stagger schedules |
| **Business process flow / desktop flow (RPA) / process mining** | Different products: guide users through stages (Dataverse BPF), automate desktop/legacy UI (Power Automate Desktop), analyse processes | Out of scope for cloud flow standards except where integrated; verify licensing |
| **Approval workflows** | Human decisions | Use the Approvals connector (Dataverse-backed); handle all outcomes, timeouts, reassign, and recording of decisions |
| **Child flow** | Reusable logic called from parent flows | Requires solution-aware flows; contract of inputs/outputs |

## Structuring a flow
- **Top-down readable order:** trigger -> validate/prepare (variables, config) -> main processing (grouped by scope) -> notifications/outputs -> error handling.
- **Scopes** group related actions, give a collapsible unit, and enable try/catch. Name by purpose.
- **Conditions and switches:** keep nesting shallow (aim for no more than about 2-3 levels); use `Switch` for many discrete values; extract complex branches into scopes or child flows. Use early exit (**Terminate** with Succeeded status for "nothing to do") to avoid deep nesting.
- **Loops:** minimise; prefer Select/Filter (see `expressions-and-data-handling.md`).
- **Parallel branches:** use to run independent actions concurrently; all branches must finish before a following action that depends on them; be careful with shared variables.
- **Variables vs Compose:** Compose for constants and intermediate values; variables only for values that change.
- **Comments and notes:** describe non-obvious intent on actions.
- **Action count:** keep manageable; a flow with hundreds of actions is hard to maintain; consider splitting by responsibility.
- **Naming:** apply `naming-conventions.md` to flows, actions, variables, scopes, child flows, solutions and environment variables where the project has no existing convention. Follow existing project conventions when present.

## Child flows and modularity
- Use child flows for logic reused by several flows (logging, notification formatting, data lookups) or to isolate long/independent processing.
- Define a clear **contract**: inputs (typed) and outputs (including status/error), documented.
- Child flows must live in the same solution context as the parent (solution-aware); both generally need to be in a solution, and the trigger/response actions used for the child contract are specific (verify current action names, for example the instant trigger plus **Respond to a PowerApp or flow**).
- Connections inside child flows use the connection references or the child flow's run-only settings: understand which identity runs the child flow ("Run only users" settings) and permissions.
- Limit call depth and avoid circular calls; handle child-flow failure in the parent.
- Weigh benefits (reuse, readability) against overhead (more flows to manage, cross-flow debugging, run counts).

## Solutions and ALM
- **Put production flows in solutions** (solution-aware flows). Benefits: packaging, versioning, connection references, environment variables, child flows, source control integration, and promotion between environments. Flows created in "My flows" outside solutions are tied to a person and are harder to promote and govern.
- **Environments:** separate **Development**, **Test/UAT** and **Production** (and a sandbox for experiments). Avoid building production solutions in the default environment where governance allows alternatives.
- **Managed vs unmanaged solutions:** unmanaged in development; export as **managed** for test/production so the deployed components are locked and removable. Verify current guidance for the organisation.
- **Connection references** decouple flow actions from specific connections: map them per environment on import, ideally to service accounts/service principals with appropriate licences.
- **Environment variables** hold values that differ per environment (URLs, site and list identifiers, email groups, flags). Types include Text, Number, Yes/No, JSON, Data source, and Secret (Secret values are stored in Azure Key Vault references; verify). Use default vs current values properly: default values ship with the solution; current values are set per environment.
- **Versioning:** use solution version numbers and change notes; keep a changelog.
- **Source control:** export/unpack solutions (Power Platform CLI `pac solution unpack`) into Git for diffs and review; use pipelines (Power Platform Pipelines, Azure DevOps, GitHub Actions with Power Platform Build Tools) to automate import, with approvals for production. Do not edit production directly.
- **Generating and packaging flows:** when the assistant generates a definition or prepares a package or solution, follow `flow-definition-generation.md`, `flow-packaging-and-solutions.md` and `flow-validation-and-deployment.md`. Solutions are the supported ALM route; non-solution packages are legacy and cannot be used with solution packages.
- **Post-deployment steps:** set connection references, set environment variable values, turn flows on (imported flows may be off), verify triggers, update sharing/ownership, run smoke tests.
- **Rollback:** keep the previous managed solution version and a process to re-import, noting data changes (flow actions already executed are not reversed).
- **Dependencies:** document dependent resources (SharePoint lists/sites, Dataverse tables, Teams, mailboxes, APIs, other flows). Ensure they exist and are named consistently across environments.

## Ownership, sharing and identity
- Production flows should have **co-owners** (a team or at least two people), not a single individual, and avoid depending on a personal account. Use a **service account** or a service principal where permitted, mindful of licensing and policy (a shared account does not remove licence requirements).
- Know the identity each action runs as: the connection owner, or the run-only user's connection, or the triggering user (depending on settings). This affects permissions, audit logs ("Modified By"), and what breaks when someone leaves.
- Reassign ownership during staff changes; schedule periodic review of orphaned flows.
- Share minimal permissions; separate who can edit from who can run.

## Security and governance
- Apply **DLP policies**; do not circumvent them. Check which connectors are Business/Non-business/Blocked in the target environment before designing.
- Protect HTTP-triggered flows: secure the callback URL (treat as a secret), prefer authenticated triggers or Azure API Management/Entra ID where appropriate, validate payloads, restrict callers (IP ranges where supported).
- Use **Secure inputs/outputs** and avoid putting secrets into plain action inputs, Compose outputs or emails. Use Secret environment variables/Key Vault.
- Be careful with data residency, personal data, and retention in run history and logs.
- Follow the organisation's approval and change process for production changes.
- The flow should not give users access to data they should not otherwise have (privilege escalation through service accounts).

## Integration with other systems and skills
- **Databases:** when flows read/write a database (SQL Server and others), keep set-based work in the database (stored procedures or queries), use least-privilege accounts, parameterise inputs, and avoid loops that issue one query per row. Database design and SQL belong to `database-development`.
- **Power BI:** flows can trigger dataset refreshes or react to data alerts; report and model design belong to `power-bi`.
- **Applications and APIs:** HTTP actions and custom connectors need authentication, error handling and rate-limit awareness; frontend or API implementation belongs to `frontend-development` or the service's own stack.
- **Power Apps:** instant flows invoked from apps need a clear input/output contract and fast response (long-running work should be asynchronous).
- Hand off cleanly: this skill covers flow design and standards, and defers other domains to their skills.

## Documentation and change management
- New flows get documentation using `flow-documentation-template.md`. Include the solution name, environment variables, connection references, owners, dependencies and deployment notes.
- Update documentation in the same piece of work as flow changes.
- Record decisions (why this trigger, why polling, why child flow) briefly; they save time later.
- Test plan: happy path, failure paths, empty/edge data, volume, permissions, and a rollback check.

## Review checklist
Flow type appropriate? Solution-aware with connection references and environment variables? Owners and service identity decided? Trigger filtered and idempotent? Structure readable (scopes, shallow nesting, no copy-paste)? Child flows only where useful with a clear contract? DLP, security and secrets handled? Dependencies, environments and deployment steps documented? Alternatives acknowledged if limits are likely to be exceeded?
