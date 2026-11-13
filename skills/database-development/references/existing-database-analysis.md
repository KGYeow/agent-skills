# Existing Database Project Analysis

Mandatory before significant changes to an existing database or data layer. Scale to the task:
a single query fix needs the relevant tables; a schema change needs dependencies and
migration history; a redesign needs the full picture.

## What to inspect
1. **Provider and version:** connection strings (without echoing secrets), driver packages, Docker/compose files, CI config, `SELECT @@VERSION` / `SELECT version()` / `SELECT VERSION()` / `SELECT * FROM v$version` / `SELECT sqlite_version()`. Also edition, compatibility level, collation/charset, time zone, SQL mode.
2. **Schema:** schemas/namespaces, tables, columns (types, nullability, defaults, identity/sequence), primary keys, foreign keys (with ON DELETE/UPDATE rules), unique and check constraints, indexes (keys, includes, filters, uniqueness), views, procedures, functions, triggers, sequences, synonyms, types, jobs/schedulers.
3. **Artefacts in the repo:** `.sql` scripts, schema dumps, database projects (SQL Server `.sqlproj`/SDK-style projects, `.dacpac`), migration folders (EF Core `Migrations/` + `ModelSnapshot`, Flyway `V*__*.sql`, Liquibase changelogs, DbUp scripts, Alembic, Rails/Django/Prisma/Knex migrations), seed data, ERDs, data dictionaries, README/ADRs.
4. **Data access code:** ORM models/mappings and configuration, repositories, raw SQL, stored procedure calls, connection management, transaction usage, retry policies.
5. **Conventions:** naming, casing, key strategy (identity vs GUID vs natural), audit columns, soft delete, temporal tables, multi-tenancy column, schema separation.
6. **Operations context:** environments, deployment pipeline, backup/restore, jobs, monitoring, existing performance diagnostics (Query Store, pg_stat_statements, slow logs, AWR).
7. **Data facts (when allowed):** row counts, distribution of key columns, growth rate, largest tables, existing slow queries, deadlock history.

## How to read common artefacts
- **EF Core migrations:** the `ModelSnapshot` is the current model; migration `Up/Down` show history; verify provider-specific annotations; check for pending model changes vs snapshot.
- **Flyway / DbUp / numbered scripts:** ordering by version/filename; repeatable scripts; never edit applied migrations (checksums).
- **Liquibase:** changeSets with ids/authors; contexts and preconditions.
- **SQL Server database projects:** declarative object definitions, pre/post-deployment scripts, publish profiles, refactor log.
- **Schema comparison output:** treat as a diff to review, not truth; check for drops and data-loss warnings.
- **ER diagrams / docs:** may be stale; confirm against actual DDL or the catalogue.
- **Stored procedure definitions:** read for dynamic SQL, transactions, error handling, dependent objects and callers.
- **Execution plans:** record whether estimated or actual; note row estimate vs actual, scans, key lookups, spills, warnings.

Catalogue queries (read-only) to list structure:
- SQL Server: `sys.tables`, `sys.columns`, `sys.indexes`, `sys.foreign_keys`, `sys.sql_modules`, `sys.dm_sql_referenced_entities`, `INFORMATION_SCHEMA.*`.
- PostgreSQL: `information_schema`, `pg_catalog` (`pg_class`, `pg_index`, `pg_constraint`), `\d+` in psql.
- MySQL/MariaDB: `information_schema`, `SHOW CREATE TABLE`.
- Oracle: `ALL_TAB_COLUMNS`, `ALL_CONSTRAINTS`, `ALL_INDEXES`, `DBA_*`/`USER_*` views.
- SQLite: `sqlite_master`, `PRAGMA table_info`, `PRAGMA foreign_key_list`.
Verify exact names for the installed version.

## Dependency analysis before changing an object
- What references it (views, procedures, functions, triggers, computed columns, jobs, reports, ORM mappings, ETL, application code, other databases/linked servers)?
- What does it reference?
- Who reads/writes it and how often?
- Are there constraints, indexes or permissions attached?
Use dependency catalogues plus a text search of the code base; neither alone is complete (dynamic SQL, application strings, external tools).

## Modification principles
1. Preserve existing data unless change is explicitly required.
2. Avoid unnecessary schema changes; prefer additive, backward-compatible changes.
3. Identify dependencies first.
4. Consider application compatibility during rollout (old and new code against old and new schema).
5. Plan migration and rollback (or a recovery plan if rollback is impossible).
6. Avoid destructive operations without explicit justification and approval.
7. Identify potential data loss: dropped or narrowed columns, type conversions, cascades, truncation, collation changes.
8. Follow existing conventions unless they are defective.
9. Validate after implementation (constraints, counts, orphan checks, plans).
10. Avoid unrelated refactoring.

## Reporting findings
Summarise: provider/version, structure style, key tables involved, relationships, constraints and indexes relevant to the task, data access approach, migration tooling, notable risks (missing keys, denormalised duplicates, no indexes on foreign keys, triggers with side effects, stale documentation), and what could **not** be verified (no data access, no plans, no production statistics). Do not invent anything not seen.
