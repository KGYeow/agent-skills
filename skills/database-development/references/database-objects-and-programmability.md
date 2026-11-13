# Database Objects and Programmability

## Where should logic live? (Context-dependent)
Neither "everything in stored procedures" nor "nothing in the database" is correct.

| Put in the database | Put in the application |
|---|---|
| Data integrity that must hold regardless of client (keys, uniqueness, checks, FKs) | Complex business workflows, orchestration, external calls |
| Set-based data-heavy operations (bulk updates, reporting aggregation) close to the data | Logic needing rich libraries, unit-testing frameworks, frequent changes with application releases |
| Security boundaries (views, procedures granting narrow access, RLS) | UI-specific formatting and presentation rules |
| Operations shared by multiple applications/tools that must be consistent | Logic that must be portable across database providers |
| Audit capture that must not be bypassed | Anything requiring distributed calls (HTTP, queues) |

Evaluate: performance (round trips, set-based efficiency), consistency across clients, maintainability and testing tooling, deployment coupling (database releases vs app releases), team skills, portability, observability/debuggability, and architectural boundaries. Keep rules in one place; avoid duplicating the same rule in both layers without a reason (constraints in the database plus friendly validation in the application is an acceptable and recommended duplication).

## Tables
Permanent tables per the modelling reference. **Temporary tables:** session/transaction scoped working sets; **table types/variables:** typed in-memory-ish sets (SQL Server table types and table-valued parameters; PostgreSQL composite/array types and `unnest`). **Partitioned tables, temporal tables, external tables** are provider-specific.

## Views
- Purpose: abstraction over joins, security (expose subset of columns/rows), stable contract for consumers (reports, applications), backward compatibility during refactors.
- A plain view stores no data; the optimiser expands it into the calling query. Complex nested views stacked on views hurt plans and readability; limit depth.
- Avoid `SELECT *` in view definitions (column changes silently break/alias; SQL Server needs `sp_refreshview` for schemabinding-less views).
- `ORDER BY` in a view is meaningless without `TOP/OFFSET` (and disallowed in SQL Server views without it); sort in the consuming query.
- Updatable views: simple single-table views may be updatable; `WITH CHECK OPTION` enforces the filter on writes; complex views require `INSTEAD OF` triggers.
- **Indexed views (SQL Server)** persist results: require `SCHEMABINDING`, deterministic expressions, `COUNT_BIG(*)` with grouping, unique clustered index; add write cost and restrictions; the optimiser may use them automatically in Enterprise (or with `NOEXPAND` in other editions). Verify edition behaviour.
- **Materialized views:** PostgreSQL (`REFRESH MATERIALIZED VIEW [CONCURRENTLY]`, needs a unique index for concurrent refresh; manual/scheduled refresh), Oracle (fast/complete refresh, query rewrite, on commit/demand), MySQL/SQL Server/SQLite have no native automatic equivalent (use summary tables with jobs, or indexed views in SQL Server). Define freshness, refresh mechanism, and cost.

## Stored procedures
- Use for encapsulating data operations, controlled access, multi-statement transactional units, and reducing round trips.
- Pros: server-side execution plan reuse, permission encapsulation, single place for data logic. Cons: versioning/testing is harder, logic split from application code, provider lock-in, procedural code is slower than set-based SQL if row-by-row.
- Good practices: clear name and parameter list; typed, validated parameters; explicit column lists; transaction and error handling (see `transactions-and-concurrency.md`); return status via output parameters/result sets/exceptions consistently; avoid hidden side effects; comment purpose and parameters; no business secrets or credentials; keep them small and composable; avoid giant procedures with branching on flags; no dynamic SQL unless needed (and then safely).
- Not automatically safe from injection (dynamic SQL inside a procedure is as dangerous as in application code).
- Versioning: scripts in source control, deployed through migrations (`CREATE OR ALTER`/`CREATE OR REPLACE` where supported); maintain compatible signatures during rollout (add optional parameters with defaults rather than altering signature in place).

## Functions
| Kind | Notes |
|---|---|
| **Scalar** | Returns one value. In SQL Server, scalar UDFs historically executed row-by-row and blocked parallelism; SQL Server 2019+ can inline some (verify), otherwise prefer inline table-valued functions or expressions. In PostgreSQL, `IMMUTABLE/STABLE/VOLATILE` marks affect optimisation and indexing; keep SQL-language simple functions inlinable. |
| **Inline table-valued (iTVF)** | A parameterised view; expanded into the calling plan; generally the best-performing function form (SQL Server). |
| **Multi-statement table-valued** | Builds a table variable; poor cardinality estimates (SQL Server); avoid for large result sets. |
| **Set-returning functions (PostgreSQL)**, **pipelined table functions (Oracle)** | Provider-specific; use `LATERAL`/`TABLE()`. |
| **Aggregate / window UDFs, CLR/extension functions** | Specialised; weigh security and deployment. |
Functions in `WHERE`/`JOIN` on columns defeat index use unless the provider supports functional indexes. Functions should not perform data modification (restricted in most providers).

## Triggers
Execute automatically on INSERT/UPDATE/DELETE (and DDL/logon events in some providers).
- **Valid uses:** audit trails, maintaining denormalised copies/summary data when no better mechanism exists, enforcing rules that cannot be declared as constraints, `INSTEAD OF` triggers for updatable views, soft-delete interception.
- **Risks:** hidden side effects, hard-to-debug cascades and recursion, performance impact on every write, ordering ambiguity, bulk operations (statement-level vs row-level semantics), interference with ORMs/bulk tools, deadlocks.
- **Practices:** keep them short and set-based; handle multi-row operations correctly (SQL Server triggers fire once per statement and use `inserted`/`deleted` pseudo-tables; PostgreSQL/Oracle/MySQL have row-level triggers using `NEW`/`OLD`, plus statement-level in PostgreSQL/Oracle); avoid network calls and long operations; document them; make them visible in schema documentation; prefer declarative constraints, temporal tables, CDC or application events when they suffice.
- Provider notes: SQL Server `AFTER`/`INSTEAD OF`, DDL and logon triggers; PostgreSQL trigger functions (`PL/pgSQL`) with `BEFORE/AFTER/INSTEAD OF`, event triggers; MySQL `BEFORE/AFTER` row triggers (no statement-level, not fired by cascading FK actions in InnoDB); Oracle compound triggers; SQLite row triggers.

## Sequences, identity and synonyms
- **Identity/auto-increment columns:** per-table counters; gaps are normal (rollbacks, caching, restarts) so never assume contiguity; do not use them for business numbering that must be gapless (use a controlled counter table with locking).
- **Sequences:** independent objects shared across tables or used before insert (SQL Server 2012+, PostgreSQL, Oracle, MariaDB 10.3+; not MySQL). Configure cache size/cycle consciously.
- `GENERATED ... AS IDENTITY` is standard SQL (PostgreSQL 10+, Oracle 12c+, SQL Server uses `IDENTITY`, MySQL `AUTO_INCREMENT`, SQLite `INTEGER PRIMARY KEY`/`AUTOINCREMENT`). Prefer identity over legacy `serial` in new PostgreSQL code.
- **Synonyms** (SQL Server, Oracle) alias objects, useful for cross-database references and abstraction; avoid obscuring ownership; PostgreSQL uses search_path/views instead.

## Types and constraints as objects
- **User-defined types:** SQL Server alias types and table types; PostgreSQL domains (reusable constrained types), enums and composites; Oracle object types. Domains/alias types centralise constraints but complicate migrations; use sparingly and consistently.
- **Enums:** PostgreSQL/MySQL native enums are compact but hard to change/order; lookup tables with FKs are more flexible and self-documenting; check constraints are a middle ground.
- **Constraints and indexes** are objects too: name them, manage in migrations (see respective references).

## Scheduled and background database jobs
SQL Server Agent, PostgreSQL `pg_cron`/external schedulers, MySQL Event Scheduler, Oracle Scheduler (`DBMS_SCHEDULER`), cloud-managed equivalents. Keep job definitions in source control, make jobs idempotent, log outcomes, alert on failure, avoid overlapping runs. Workflow orchestration beyond data tasks belongs to automation tools (e.g. `power-automate`) or application schedulers.

## Error handling in procedural code
Provider-specific: SQL Server `TRY...CATCH`, `THROW` (preferred over `RAISERROR`), `SET XACT_ABORT ON`; PostgreSQL `EXCEPTION` blocks (each block with exception creates a subtransaction: avoid in tight loops), `RAISE`; MySQL `DECLARE ... HANDLER`, `SIGNAL`; Oracle `EXCEPTION WHEN`, `RAISE_APPLICATION_ERROR`. Do not swallow errors; roll back and rethrow with context; include enough information to diagnose without leaking sensitive data.

## Procedural code quality
Set-based first; avoid cursors/loops unless the operation is inherently sequential or batching; parameterise; minimise transaction scope; deterministic behaviour; documented; unit/integration tested (see `testing-and-quality.md`); source-controlled; reviewed for dependencies before alteration.
