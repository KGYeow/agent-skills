# Documentation, Deployment, Security, and Governance

# Part A. Documentation

Produce this documentation set only when the user explicitly asks to create or implement a
Power BI report or solution. Do not produce it for conceptual questions or isolated DAX/M
requests. Documentation must reflect the proposed or implemented solution; update it
whenever the implementation changes. Use names exactly as they appear in the model and report.

Label content as **Verified** (confirmed in the built solution) or **Proposed** (to be
tested) when the solution is not yet implemented.

## A1. Report overview

| Item | Detail |
|---|---|
| Suggested report name | [Title Case business name] |
| Business purpose | [What decision/problem it supports] |
| Target audience | [Roles and how they use it] |
| Reporting objectives | [What users should be able to do/know] |
| Data sources | [Systems/tables; refresh cadence; owners] |
| Main KPIs | [Names with one-line definitions; link to the KPI spec] |

## A2. Report page documentation (one block per page)

| Item | Detail |
|---|---|
| Page name | |
| Purpose | |
| Intended audience | |
| Visuals | [Visual title - type - purpose - fields/measures] |
| Filters and slicers | [Which, scope (visual/page/report), default values, synced or not] |
| Interactions and navigation | [Cross-filtering rules, drill-through targets, tooltips, bookmarks, buttons] |
| Important business logic | [Definitions, exclusions, time basis] |

## A3. Semantic model documentation

| Table | Role | Grain | Purpose | Key columns |
|---|---|---|---|---|
| [Name] | Fact / Dimension / Bridge / Helper | [One row per ...] | | |

Relationships:

| From (many side) | To (one side) | Cardinality | Filter direction | Active |
|---|---|---|---|---|
| Sales[Customer Key] | Customer[Customer Key] | Many-to-one | Single | Yes |

Also document: important columns and their meaning, calculated columns and tables (and
why they are not upstream), hierarchies, the Date table configuration, storage mode, and
security roles.

## A4. DAX documentation (for relevant measures)

| Field | Detail |
|---|---|
| Measure name | |
| Business definition | |
| DAX expression | (complete) |
| Calculation explanation | |
| Dependencies | [Measures, columns, relationships, Date table] |
| Assumptions | [Blanks, partial periods, non-additive behavior] |

## A5. Power Query documentation

| Query | Group | Role | Source | Key transformation steps | Parameters | Depends on | Loaded |
|---|---|---|---|---|---|---|---|
| stg_SalesOrders | Staging | Raw extract | [Source/object] | Select columns; filter rows | ServerName, DatabaseName | (none) | No |
| Sales | Model Tables | Fact | stg_SalesOrders | Type conversion; derived columns | | stg_SalesOrders | Yes |
| Last Refresh | Support | Utility | (computed) | Convert UTC to local time | TimeZoneOffsetHours | (none) | Yes |

Group and load values follow `power-query-organisation.md`. A measure table such as
`_Measures` is documented under the semantic model (section A3), not here, unless it was
created through Enter Data, in which case it also appears here as a loaded Model Tables query.

Include: parameters and their purposes, functions, folding notes, error-handling approach,
refresh strategy (full / incremental) and why.

## A6. Deployment and operational documentation (where applicable)

- Workspace and environment (development / test / production) and promotion method.
- Refresh configuration: schedule, time zone, incremental policy, failure notification.
- Gateway dependencies: which sources, gateway type, owners.
- Security: roles, RLS rules, OLS (if used), workspace roles, app audiences.
- Credentials: where they are configured (not their values).
- Monitoring, maintenance tasks, troubleshooting steps, known limitations, ownership.

## A7. Worked example (generic and abbreviated)

**Report overview**

| Item | Detail |
|---|---|
| Suggested report name | Sales Performance Overview |
| Business purpose | Let regional managers track sales against prior year and target, and spot underperforming products. |
| Target audience | Regional managers (weekly review); executives (monthly summary) |
| Reporting objectives | Understand current-year performance, identify regions and products driving variance |
| Data sources | Sales order table and product/customer master data from the company data warehouse; targets maintained by the finance team; refreshed daily |
| Main KPIs | Sales Amount, Sales Amount YoY %, Gross Margin %, Order Count (definitions in the KPI specification) |

**Page: Regional Performance**

| Item | Detail |
|---|---|
| Purpose | Compare regions and see trend |
| Audience | Regional managers |
| Visuals | Sales Amount (card, with YoY %); Monthly Sales Trend (line, current vs prior year); Sales Amount by Region (sorted bar); Region Detail (table, drill-through enabled) |
| Filters and slicers | Fiscal Year (single select, synced), Region (multi-select, page scope), Product Category |
| Interactions | Bar chart cross-filters the table; line chart does not filter other visuals; drill-through to Product Detail |
| Business logic | Sales exclude cancelled orders; Year-over-year compares the same period in the prior year |

**Semantic model**

| Table | Role | Grain | Purpose |
|---|---|---|---|
| Sales | Fact | One row per order line | Quantities and prices for sales analysis |
| Customer | Dimension | One row per customer | Customer attributes |
| Product | Dimension | One row per product | Product attributes and category hierarchy |
| Date | Dimension | One row per day | Calendar and fiscal attributes (marked as date table) |

**Measure documentation**

| Field | Detail |
|---|---|
| Measure name | Sales Amount YoY % |
| Business definition | Percentage change in sales amount versus the same period in the prior year |
| DAX expression | `VAR SalesCurrent = [Sales Amount] VAR SalesPriorYear = [Sales Amount PY] RETURN DIVIDE ( SalesCurrent - SalesPriorYear, SalesPriorYear )` |
| Explanation | Reads the current and prior-year amounts, divides the change by the prior-year amount, returns blank when there is no prior-year amount |
| Dependencies | [Sales Amount], [Sales Amount PY], Date table |
| Assumptions | Date table is marked and contiguous; current partial periods compare against the full prior period unless limited |

---

# Part B. Deployment, security, and governance

Feature availability depends on license (Free, Pro, Premium Per User, Fabric/Premium capacity),
tenant settings, and region. Do not assume a feature is available; verify against current
Microsoft documentation and the user's environment.

## B1. Workspaces and environments

- Organise workspaces by purpose, team, and environment (development, test, production).
  Keep production workspaces locked down; limit who can publish.
- Separate content (reports) from shared semantic models where reuse and consistency matter.
- Use clear workspace names and descriptions; assign owners.
- Deployment pipelines (development -> test -> production) require a capacity-based license
  (verify); use deployment rules to switch parameters (such as data source server) between stages.
- Publish to a controlled workspace; use apps for distribution to consumers rather than
  sharing workspace access.

## B2. Version control and project files

- Prefer the PBIP/TMDL format for source control (text-based diffs, reviewable changes).
- Use branches and pull requests for changes; do not edit production items directly.
- Ignore local cache and settings files; do not commit data, credentials, or `.pbi` cache.
- Fabric Git integration can connect workspaces to a repository (verify availability and
  supported item types).
- Keep a changelog of semantic model changes that affect downstream reports.

## B3. Semantic model publishing and refresh

- Publish from Desktop or deploy via pipelines/Git; avoid manual overwriting of shared models.
- Scheduled refresh: set the time zone, frequency within license limits (the maximum number
  of daily refreshes differs by license; verify current limits), and failure notifications.
- Incremental refresh for large tables (requirements in `data-preparation-and-modelling.md`).
- Check refresh history after releases; monitor durations to catch regressions.
- For large models, consider the large semantic model storage format (capacity-dependent; verify).

## B4. Gateways and credentials

- On-premises sources need an on-premises data gateway (standard mode for shared use;
  personal mode is for individual use only and is not suited to production). Cloud sources
  generally do not need a gateway; sources in private networks may need a virtual network
  gateway (verify).
- Install gateways on reliable servers, consider clustering for high availability, and keep
  them updated.
- Configure data source credentials and privacy levels in the Service or gateway; do not
  embed credentials in M code or files.
- Prefer service accounts or managed identities for scheduled refresh over personal accounts
  tied to a single person (verify support for the connector). Document the owner.
- Credential expiry and account changes are a common cause of refresh failures; document the
  renewal process.

## B5. Row-level security (RLS)

- Define roles in the model with DAX filter expressions on tables (static roles filter by
  fixed values; dynamic roles filter using `USERPRINCIPALNAME()` or `USERNAME()` against a
  security mapping table).
- Prefer dynamic RLS with a mapping table for many users; keep the security table maintained
  and tested.
- Assign users or groups to roles in the Service. RLS applies to users with the Viewer role;
  workspace roles that can edit content (Admin, Member, Contributor) are not restricted by
  RLS (verify for the specific scenario).
- Test with "View as" in Desktop and in the Service for sample users, including users in no
  role and users in several roles.
- Be aware of interactions: bidirectional relationships, DirectQuery, and Live connections
  have specific RLS behaviors; verify.
- Document each role's rule and the business reason.

## B6. Object-level security (OLS)

- OLS hides tables or columns from specific roles. It is typically authored with an external
  tool or in the model definition (TMDL/TMSL), not through the basic Desktop role dialog
  (verify for current Desktop versions).
- Understand the effect on reports: visuals referencing hidden objects break for those roles.
- Test with each role. Document which objects each role cannot see.

## B7. Workspace roles, permissions, and sharing

- Roles: Admin, Member, Contributor, Viewer. Apply least privilege; use security groups,
  not individuals.
- Use Build permission to control who can create content on a semantic model.
- Use apps with audiences for consumers; avoid broad workspace membership.
- Understand sharing links versus app access; review periodically.

## B8. Data sensitivity and governance

- Classify data; apply sensitivity labels where the organisation uses them (verify tenant
  support) so protection follows exports.
- Endorse shared semantic models (Promoted/Certified) per the organisation's governance.
- Review export and sharing settings for sensitive content.
- Maintain data-lineage awareness (lineage view) so changes to sources are understood.
- Document ownership, support contacts, SLA, and the process for changes.
- Audit and monitoring: use the organisation's available audit logs and usage metrics.

## B9. Pre-release checklist

- [ ] Parameters point at the correct environment.
- [ ] Credentials and gateway configured; refresh tested end to end.
- [ ] RLS/OLS roles tested; no unintended access.
- [ ] Validation against the source documented (`performance-and-validation.md`).
- [ ] Performance acceptable on the slowest page.
- [ ] Documentation updated to match the release.
- [ ] Ownership, monitoring, and support path defined.
