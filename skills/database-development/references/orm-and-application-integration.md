# ORM and Application Integration

Database responsibilities (schema, integrity, indexes, security, performance of queries) are
distinct from application data-access responsibilities (mapping, connections, units of work).
Neither can compensate for the other: a good ORM does not fix a bad schema, and a good schema
does not fix N+1 queries. Application server code beyond the data-access layer follows the
application's own stack and conventions.

## First, investigate the existing approach
Identify: data-access technology and version (EF Core, Dapper, ADO.NET, Hibernate/JPA, MyBatis, jOOQ, Prisma, TypeORM, Sequelize, SQLAlchemy, Django ORM, ActiveRecord, GORM, Knex, raw drivers), how connections/transactions are managed, mapping style (code-first, database-first, hand-written SQL), repository/service layering, migrations tool, logging of SQL, retry policies, and tests. **Follow it.** Do not introduce an ORM, a repository abstraction, or a second data-access library without a demonstrated need.

## Options and trade-offs (Context-dependent)
| Approach | Strengths | Weaknesses | Fit |
|---|---|---|---|
| **Full ORM** (EF Core, Hibernate, SQLAlchemy ORM, Django ORM, Prisma) | Productivity, change tracking, migrations, strong typing, relationship navigation | Hidden SQL, N+1, over-fetching, impedance mismatch, complex queries awkward, performance tuning requires understanding generated SQL | CRUD-heavy line-of-business apps |
| **Micro-ORM** (Dapper, MyBatis, jOOQ, SQLAlchemy Core, Knex) | Explicit SQL, fast, simple mapping, full control | More manual SQL and mapping, no change tracking | Performance-sensitive reads, reporting, SQL-first teams |
| **Raw driver / ADO.NET / JDBC** | Maximum control | Boilerplate, easy to misuse (leaks, injection) | Bulk ops, specialised cases, libraries |
| **Stored procedure-centred** | Central data logic, permission encapsulation | Harder versioning/testing, split logic | Existing procedure-heavy systems, strict DB-level security |
| **Hybrid** | ORM for writes/CRUD, micro-ORM/SQL/views for complex reads | Two mechanisms to maintain | Common and pragmatic |
Mixing is acceptable when deliberate and documented (e.g. EF Core for commands, Dapper for reporting queries).

## Connections and pooling
- Connections are expensive; use the driver's **connection pool** (ADO.NET, JDBC via HikariCP/DBCP, pgBouncer/PgCat for PostgreSQL, ProxySQL for MySQL) rather than opening one per operation manually without pooling.
- **Open late, close early:** acquire a connection, run the work, release (dispose/`using`/`try-with-resources`/context manager) so it returns to the pool. Leaks exhaust the pool.
- Size pools to database capacity (total across all application instances must stay below `max_connections`/worker limits); more connections do not mean more throughput. PostgreSQL has a process-per-connection cost: use an external pooler for many clients.
- Avoid holding connections during slow external calls; avoid long-lived transactions on pooled connections.
- Set timeouts: connect timeout, command timeout, pool wait timeout; handle cancellation tokens.
- Resilience: transient fault retries (EF Core `EnableRetryOnFailure`, Polly, driver settings), careful with non-idempotent commands and user-initiated transactions (use execution strategies that retry the whole unit).
- Serverless/scale-to-zero databases: cold-start latency; configure retries.
- Prepared statement/pooler compatibility (PgBouncer transaction pooling vs server-side prepared statements).

## Parameterised commands
Always bind parameters; never interpolate user input into SQL strings (see `security.md`). Specify parameter types/sizes where drivers infer poorly (e.g. avoid sending `nvarchar` for `varchar` columns in SQL Server because implicit conversion can block index seeks; configure `IsUnicode(false)` / column type mapping in the ORM). Use array/table-valued parameters or `= ANY($1)`/JSON-to-rows for large `IN` lists instead of building long SQL strings.

## Transactions in application code
- Use the ORM/unit-of-work transaction mechanisms; keep the scope explicit and short; one `SaveChanges`/commit per business operation.
- Avoid ambient transaction surprises (nested scopes, async flow, accidental promotion to distributed transactions).
- Ensure retries wrap the whole transaction.
- Choose isolation level deliberately; set at transaction level, not globally.
- Concurrency tokens: map `rowversion`/version columns for optimistic concurrency and handle conflict exceptions with a defined resolution (see `transactions-and-concurrency.md`).

## Loading strategies and N+1
- **Lazy loading:** related data loaded on first access; convenient but causes **N+1 queries** (one query for the list, then one per row) and surprises outside of the session/context.
- **Eager loading:** `Include` (EF), `JOIN FETCH` / entity graphs (JPA), `select_related` / `prefetch_related` (Django), `joinedload` / `selectinload` (SQLAlchemy), `include` (Prisma): load known needed relations in one or few queries. Beware cartesian explosion with multiple collection includes (use split queries / separate queries / projections).
- **Explicit loading:** load related data on demand deliberately.
- **Projection to DTOs** (select only needed columns) is usually the best for reads: reduces data transfer and memory and avoids tracking.
- **Detect N+1:** enable SQL logging in development, use query counters/analysers/APM traces, and assert query counts in tests for hot paths.
- Pagination in the database, not in memory; avoid loading entire tables then filtering in application code (client-side evaluation).
- Unbounded collections: add limits.

## Entity tracking and updates
- Change tracking costs memory/CPU: use no-tracking/read-only queries for reads (`AsNoTracking`, read-only transactions/sessions).
- Bulk operations: ORMs are slow row-by-row for large changes; use set-based `ExecuteUpdate`/`ExecuteDelete` (EF Core 7+), bulk libraries, raw SQL, or provider bulk APIs.
- Avoid accidentally updating all columns; avoid loading entities just to delete them by id when a direct delete suffices.
- Map schema precisely (types, precision, nullability, max lengths, keys, indexes, delete behaviour). Do not let ORM convention silently choose `nvarchar(max)` or `datetime` when the domain needs otherwise.
- Keep migrations reviewed (see `migrations-and-schema-versioning.md`); do not let the ORM auto-migrate production silently.
- Mapping for soft delete (global query filters) and multi-tenancy filters: ensure they cannot be bypassed accidentally (raw SQL, includes, `IgnoreQueryFilters`).

## Raw SQL and stored procedures from application code
- Use when the ORM cannot express an efficient query, for reporting, bulk, full-text, window functions, or required procedures.
- Use the library's safe parameter APIs; map results to typed DTOs; keep SQL in versioned files/constants, not scattered strings; test it against the real provider.
- Stored procedure integration: call with typed parameters; handle output parameters and multiple result sets deliberately; keep the procedure signature versioned and compatible with deployed application versions.
- Database-first approaches generate models from the schema (scaffolding); regenerate carefully, avoid editing generated code, and use partial classes/configuration for customisation.

## Data access layer patterns
- **Repository / Unit of Work:** useful to isolate persistence, centralise query logic, or enable testing, but a full ORM context already implements unit-of-work and repository-like behaviour; a generic repository on top of EF Core/Hibernate often adds indirection without value and hides query capabilities. Prefer purpose-specific query objects/services or direct use of the ORM in application services unless the project has a reason (multiple data sources, strict layering policy, testing strategy).
- **CQRS-lite:** separate read models (projections/views/SQL) from write models when reads and writes diverge; full CQRS/event sourcing only for demonstrated need.
- **Specification/query objects** for reusable filters.
- **Outbox pattern** to publish events atomically with database changes.
- **Optimistic concurrency + idempotency keys** for APIs.
- **Mapping errors:** translate provider-specific exceptions (unique violation, FK violation, deadlock, timeout) into application-level results or retries; do not leak raw database errors to clients.
- API-level pagination/filtering/sorting must map to indexed, whitelisted columns (see `indexing-and-performance.md`).
- Do not expose database entities directly through APIs; use DTOs to avoid over-posting and leaking columns.

## Provider differences that surface in applications
Pagination syntax, upsert, case sensitivity (collation), time zone handling (`DateTime` kinds vs `timestamptz`), boolean mapping, GUID storage/sorting order, identifier quoting/length limits, decimal precision defaults, transaction isolation defaults, JSON column mapping, array types, sequence/identity behaviour, and error codes. Test application code against the real provider (not just in-memory or SQLite substitutes) when behaviour matters.

## Review checklist
Connections released? Pool sized sensibly? Parameterised? N+1 avoided on hot paths? Read queries projected/no-tracking? Transaction scope explicit, short and retry-safe? Concurrency tokens handled? Raw SQL tested and safe? Generated SQL inspected for critical queries? Query filters (tenant/soft-delete) reliable? Provider-specific exceptions handled? No credentials in code?
