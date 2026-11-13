# Database Testing and Quality Assurance

Do not rely exclusively on application unit tests. Mocks and in-memory fakes (including
SQLite standing in for another provider) do not reproduce constraints, isolation behaviour,
locking, collation, type semantics, query plans or provider-specific SQL. Test database behaviour against the
real provider (or a faithful container of the same engine and major version).

Use the project's existing test stack; if none exists for the database, propose a minimal one and ask before adding heavy tooling.

## What to test
| Area | What to verify |
|---|---|
| **Schema validation** | Objects exist with expected columns, types, nullability, defaults, keys, indexes; schema matches migrations/ORM model (drift detection); naming conventions |
| **Constraints** | Each PK/UNIQUE/FK/CHECK/NOT NULL rejects bad data: duplicate keys, orphan rows, invalid ranges, NULL in required columns, boundary values; cascade/restrict behaviour; deferred constraints |
| **Query correctness** | Expected rows for typical, empty, NULL, duplicate, boundary and multi-tenant data; join cardinality (no row multiplication); ordering and pagination stability; time-zone and date boundary cases; collation/case sensitivity |
| **Stored procedures / functions** | Inputs/outputs, edge cases, error paths, permissions, idempotency, result set shapes, side effects, transactions and rollbacks |
| **Triggers** | Single and multi-row statements, bulk operations, recursion, audit rows, performance on batch, failure behaviour |
| **Views / materialized views** | Definition correctness, refresh behaviour, permissions, column contracts |
| **Transactions** | Atomicity (failure mid-way leaves no partial state), rollback behaviour, savepoints, error propagation, retry safety |
| **Concurrency** | Two-session interleavings: lost updates, duplicate prevention under races, deadlock handling and retry, optimistic concurrency conflicts, queue claiming (`SKIP LOCKED`) |
| **Data integrity** | Orphan, duplicate and invariant queries on realistic data; reconciliation after loads |
| **Migrations** | Empty -> latest; previous release -> latest on seeded data; data preserved; idempotent re-runs where required; rollback/forward-fix path; time/lock on production-sized copy |
| **Security** | Runtime account cannot DDL or read forbidden schemas; RLS prevents cross-tenant reads/writes; injection attempts fail; masked data in non-production |
| **Integration** | Application + ORM against the real database: mappings, query counts (N+1 guards), transactions, error translation |
| **Performance** | Key queries and endpoints with realistic data volumes: duration, reads, plan shape, index usage; regression thresholds; load tests for contention |
| **Regression** | Every bug fix gets a test (or validation script) that fails before and passes after |

Test failures as well as success: duplicates, invalid relationships, NULLs, boundary values (max length, min/max numeric, date extremes), large datasets, concurrent modifications, transaction failures, rollback behaviour, and migration failures (partial application, re-run).

## Frameworks and tools (examples, not requirements)
- **SQL Server:** tSQLt (unit tests in T-SQL), SQL Server database project tests, Testcontainers/Docker, LocalDB.
- **PostgreSQL:** pgTAP, Testcontainers, ephemeral databases per test run/template databases.
- **MySQL/MariaDB:** MyTAP, Testcontainers.
- **Oracle:** utPLSQL.
- **Application-level:** xUnit/NUnit/MSTest + Testcontainers (.NET), JUnit + Testcontainers, pytest fixtures (Python), Jest/Vitest with a real database container, Respawn (reset data), Flyway/Liquibase test migrate.
- **Schema/drift:** schema comparison tools, migration `validate`, ORM `migrations has-pending-model-changes` checks.
- **Load:** pgbench, HammerDB, sysbench, k6 or application-level load tests; plan comparison via `EXPLAIN` snapshots.

## Test data management
- **Never use real production data** in tests unless masked/anonymised and approved; avoid personal/regulated data in repositories.
- Generate deterministic test data (builders, factories, seed scripts) with realistic distributions (skew, NULLs, duplicates, long strings, Unicode, time zones).
- Keep minimal fixtures for unit-level tests; larger synthetic datasets for performance tests (volume and cardinality matter more than content).
- Reference data seeded via migrations or fixtures consistently.
- Independent tests: each test sets up its own data or runs in a transaction rolled back at the end (not valid for tests of commits, concurrency or DDL; use fresh databases/containers or cleanup tools).
- Avoid order dependence and shared mutable state; make tests parallel-safe via separate databases/schemas or unique keys.
- Reset strategy options: transaction rollback, truncate/delete cleanup (Respawn), database snapshot/restore, template database cloning (PostgreSQL `CREATE DATABASE ... TEMPLATE`), disposable containers per run.

## Database isolation for tests
Dedicated test database/instance/container per run or per suite; never run tests against shared development, staging or production data stores; configure test connection strings through environment variables or secrets; protect against pointing at the wrong environment (guard clauses checking database name/host).

## Practices
- Arrange-Act-Assert with clear names stating behaviour and condition.
- Assert specific outcomes, including the exact constraint or error type, not just "an error occurred".
- Make tests deterministic: control time (inject clocks), time zones, collation, random seeds, sort orders (always `ORDER BY` in assertions), and sequence values (do not assert specific identity numbers).
- Verify plans/regressions for critical queries using stable signals (index used, no scan on large table, logical reads under a threshold) rather than exact plan text.
- Keep tests fast: reuse containers, apply migrations once per suite.
- Run in CI with the same engine version as production; test supported versions when you target several.
- Run schema/migration tests on every change to migrations.
- Treat flaky tests (often concurrency/time/order) as defects.

## Verifying your own database change (minimum)
1. Syntax check on the target provider/version (run against a scratch database if available).
2. Apply migration on an empty database and on a copy with representative data; confirm results and timings.
3. Run constraint/invariant/orphan/duplicate checks.
4. Run affected application tests plus new tests for the change.
5. Compare query results before/after for rewritten queries; capture plan/IO before/after for optimisations.
6. State clearly what could not be run (no database access, no production-size data, no concurrency test).
