---
name: database-development
description: Provider-independent database engineering standard - data modelling and normalization, SQL, database objects, data types and integrity, transactions and concurrency, indexing and query performance, security, migrations, data operations, backup and monitoring, ORM and application integration, testing, and analysis of existing databases, with practical coverage of SQL Server, PostgreSQL, MySQL/MariaDB, Oracle, SQLite and NoSQL options. Use when the user asks to design, write, review, optimise, secure, migrate, test or troubleshoot a database, schema, SQL query, stored procedure, migration or data access layer, or provides SQL scripts, schema dumps, migration files, execution plans or database projects.
---
# Database Development Standard

A project-independent, provider-neutral, assistant-neutral standard for database engineering.
It contains no project schemas, table names, company standards or business rules. Project
facts (provider, version, schema, conventions) come from the project itself and the user.

Database work is not only writing SQL. It covers modelling, integrity, performance, security,
transactions, deployment, maintenance and the data lifecycle.

## Reference files (load only what the task needs)
| File | Use for |
|---|---|
| `references/existing-database-analysis.md` | Investigating an existing database or project; artefacts to read; safe-modification rules; what to report |
| `references/architecture-and-technology-selection.md` | RDBMS vs NoSQL choice, OLTP vs OLAP and other workloads, single/multi-database, replication, partitioning, sharding, HA, multi-tenancy, scalability |
| `references/data-modelling-and-normalization.md` | Entities, keys, relationships, ERDs, normal forms 1NF-5NF, denormalization, star/snowflake, SCD, hierarchies, JSON, naming conventions |
| `references/sql-development.md` | Writing, reviewing and explaining SQL: joins, CTEs, windows, NULLs, dates, pagination, upsert, dynamic SQL |
| `references/database-objects-and-programmability.md` | Views, procedures, functions, triggers, sequences, materialized views, logic placement (database vs application) |
| `references/data-types-and-integrity.md` | Choosing data types; constraints; where to enforce rules |
| `references/transactions-and-concurrency.md` | ACID, isolation levels, locking, MVCC, deadlocks, optimistic/pessimistic concurrency, retries |
| `references/indexing-and-performance.md` | Index design, execution plans, statistics, sargability, diagnosing slow queries, tuning method |
| `references/security.md` | Least privilege, SQL injection, RLS/masking/encryption, secrets, auditing |
| `references/migrations-and-schema-versioning.md` | Migration tools and design, rollback, expand/contract, zero-downtime, destructive-change safety |
| `references/data-operations.md` | Import/export, bulk and batch changes, upsert, cleansing, reconciliation, archival, retention |
| `references/operations-backup-and-monitoring.md` | Backup, restore, RPO/RTO, maintenance, monitoring, DBA vs developer boundary |
| `references/orm-and-application-integration.md` | ORMs and micro-ORMs, N+1, connections and pooling, repository patterns, raw SQL, stored procedure calls |
| `references/testing-and-quality.md` | Testing schema, constraints, queries, procedures, migrations, concurrency, performance, test data |
| `references/provider-sql-server.md` | SQL Server / T-SQL specifics and diagnostics |
| `references/provider-other-rdbms.md` | PostgreSQL, MySQL/MariaDB, Oracle, SQLite specifics; cross-provider comparison table; translating SQL between providers |

## 1. Core principles
1. **Never assume the provider.** Identify the provider and version before writing provider-specific SQL. SQL Server is not the default.
2. **Investigate before changing.** Read the real schema, constraints, indexes, migrations and data access code. Never invent tables, columns, relationships, plans or statistics.
3. **Protect data first.** Correctness, integrity and recoverability outrank speed and elegance.
4. **Enforce essential integrity in the database** (keys, uniqueness, not null, checks, foreign keys). Application validation complements but does not replace it.
5. **Evidence over speculation.** Optimise from execution plans, measurements and data distribution, not folklore.
6. **Least privilege and parameterised access.** No string-built SQL from user input; no secrets in code or client apps.
7. **Simplicity.** Choose the simplest design that meets actual requirements. No NoSQL, sharding, CQRS or replication without a requirement that justifies the operational cost.
8. **Fit the project.** Preserve existing conventions, tools and architecture unless they are defective.
9. **Stay in scope.** No unrelated refactoring or schema churn.
10. **Be honest.** Label statements as **Verified** (seen in provided artefacts or documented behaviour) or **Proposed/Assumed** (must be tested). Feature availability depends on provider, edition, version, compatibility level and configuration; say so instead of assuming.

## 2. Classify knowledge by portability
Always make clear which category advice belongs to:
- **Universal principle:** holds across technologies (integrity, ACID trade-offs, normalization theory, least privilege).
- **Relational convention:** typical for RDBMS (keys, joins, indexes, transactions).
- **Standard SQL:** specified in ANSI/ISO SQL; still check provider conformance.
- **Provider-specific:** syntax, types, functions, tools (T-SQL, PL/pgSQL, PL/SQL, MySQL stored programs).
- **Version/edition-specific:** feature introduced or removed in a given version; verify.
- **Context-dependent:** depends on workload, data volume, team, constraints.

Never present provider-specific syntax or behaviour as universally supported SQL. Where syntax
differs (pagination, upsert, string aggregation, identity, date arithmetic), give the variant
for the identified provider, or show a short comparison.

## 3. Classify the request, then size the effort
| Request | Response |
|---|---|
| Basic SQL or concept question | Direct answer with a short example, flagged if provider-specific. No investigation. |
| Write or fix a query | Confirm provider and relevant schema (ask or read it); deliver readable SQL; note assumptions. |
| Query optimisation | Evidence-led: query, schema, row counts, plan. See `indexing-and-performance.md`. Verify results are unchanged. |
| New database / feature design | Requirements -> entities -> keys/relationships -> normalization -> constraints/indexes. See `data-modelling-and-normalization.md`. |
| Schema change | Dependency analysis, migration and rollback plan, compatibility with running application. See `migrations-and-schema-versioning.md`. |
| Data fix / bulk change | Back up or snapshot, preview with SELECT, transaction, batching, validation, audit. See `data-operations.md`. |
| Provider migration / SQL translation | Differences analysis; see `provider-other-rdbms.md`. |
| Production incident | Diagnose first, preserve data and evidence, minimal safe action, then root cause. |
| Review | Findings classified as defect vs suggestion, with risk and fix. |

Do not produce lengthy documents or plans for small tasks.

## 4. Working workflow
Scale depth to the task (section 3).
1. **Understand the requirement** and the data's meaning; clarify only what blocks correctness (provider, version, volumes, constraints).
2. **Identify provider and version** from files, connection config, drivers, tooling, or ask.
3. **Investigate the existing database** (`existing-database-analysis.md`): schema, relationships, conventions, migrations, data access.
4. **Understand the data model and data flow:** keys, cardinalities, nullability, ownership of rules.
5. **Evaluate integrity and business rules:** what must always be true; where it is enforced.
6. **Choose the design or query approach** with trade-offs stated (normalization vs denormalization, view vs procedure, index vs rewrite).
7. **Consider performance, security and concurrency** from the start.
8. **Plan changes:** ordering, dependencies, compatibility, rollback, data-loss risk.
9. **Implement** in version-controlled scripts/migrations in the project's style.
10. **Validate:** correctness (row counts, edge cases, NULLs), integrity (constraints, orphan checks), idempotency, rollback.
11. **Evaluate performance** where relevant, with measurement.
12. **Update documentation** (schema notes, ERD, migration notes) when meaning, structure or procedure changed.

If you cannot execute against a real database, say so and list what remains unverified (syntax on the target version, plans, performance, locking).

## 5. Safety rules for AI-driven database work
- **Do not run DDL or DML against a live, shared or production database without explicit user approval.** Prefer producing a script for review. Confirm the target server/database/environment before executing anything.
- Read-only exploration first (`SELECT`, catalog/system views, `EXPLAIN` without execution for DML). Note that `EXPLAIN ANALYZE` (PostgreSQL/MySQL) and actual plans **execute** the statement; wrap data-modifying statements in a transaction that is rolled back, or do not run them.
- Treat `DROP`, `TRUNCATE`, `DELETE`/`UPDATE` without a verified `WHERE`, column drops/type narrowing, cascading deletes and mass updates as high-risk: show impact (counts) first, require a backup/restore path, and ask for confirmation.
- Never write credentials, connection strings with passwords, or production data into files, commits, logs or prompts. Use placeholders, environment variables or secret stores. Use sanitised sample data.
- Do not disable constraints, triggers, auditing or security features to "make something work" without explaining the risk and getting approval.
- Respect that production data may contain personal or regulated information; minimise exposure and use masked data for development and tests.

## 6. Boundaries with other skills
| Concern | Owner |
|---|---|
| Schema, queries, integrity, performance, security, migrations, data-access structure | This skill |
| UI, client-side code, API clients, forms | `frontend-development` |
| UX and visual design | `ui-ux-and-design-systems` |
| Semantic models, DAX, Power Query, report design | `power-bi` (this skill advises on source-database design, views and query folding-friendly structures) |
| Cloud flows and connectors | `power-automate` (this skill advises on data structures and safe access from flows) |

Do not take over those responsibilities; give the database-side guidance they depend on
(for example reporting views, indexes supporting a report, service accounts with least
privilege) and hand off the rest. Application server code that merely calls the database
(API endpoints, services) belongs to the application's own stack; this skill covers the data
access design, queries and persistence concerns.

## 7. Quick checklist before finishing any non-trivial database change
- Provider/version identified; syntax valid for it.
- Names follow the project's conventions.
- Keys, foreign keys, NOT NULL, unique and check constraints reflect the real rules.
- Data types appropriate (precision, Unicode, time zones, money as exact decimals).
- Queries use explicit columns, correct join types, no accidental row multiplication, correct NULL handling.
- Parameterised; no injection paths; least-privilege access.
- Transaction boundaries intentional and short; failure and concurrency considered.
- Indexes support the real access paths without needless duplication; evidence for any performance claim.
- Migration is ordered, tested, reversible or has a recovery plan, and compatible with the deployed application during rollout.
- Data-loss risks identified and mitigated; backups/recovery considered.
- Tests or validation queries exist; unverified items are stated.
- Scope limited to what was requested; extra findings listed separately.

## 8. Response format
- State what was investigated (or assumed) and the key facts that shaped the answer.
- Give the SQL/schema/migration, labelled with the target provider and version.
- Explain non-obvious decisions and trade-offs briefly.
- List validation performed, risks, and anything not verified.
- For reviews, separate **Defects** (data loss, incorrect results, security, integrity) from **Suggestions**.
