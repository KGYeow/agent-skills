# Migrations and Schema Versioning

The schema is code: version-controlled, reviewed, tested and deployed automatically and
repeatably. Never rely on manual changes to production.

## Principles
1. **Every schema change is a script/migration in source control**, applied by an automated, auditable process, and recorded in a history table (`__EFMigrationsHistory`, `flyway_schema_history`, `DATABASECHANGELOG`, `SchemaVersions` in DbUp, `alembic_version`, etc.).
2. **Immutable once applied:** never edit a migration that ran in a shared environment (checksums fail, environments diverge). Add a new migration to correct it.
3. **Small, focused, ordered migrations** with deterministic ordering (timestamp or sequential version); resolve conflicts from parallel branches before merge.
4. **Inspect the project's existing approach first** (tool, folder, naming, baseline). Do not introduce another tool in a project that has one. Do not assume a particular tool is available.
5. **Environments converge:** same migrations from dev to production; no environment-specific schema differences except through configuration.
6. **Separate identity:** migrations run with a deployment account that has DDL rights; runtime application accounts do not.
7. **Test migrations** on a copy of realistic data and from a clean database (empty -> latest) and from the previous release (N-1 -> N).

## Tools and approaches
| Approach | Notes |
|---|---|
| **EF Core Migrations** | Code-first, model snapshot, generates `Up/Down`; review generated SQL (`dotnet ef migrations script --idempotent`); customise with raw SQL for data moves, indexes, partial indexes; renames can generate drop/add (data loss) unless `RenameColumn/RenameTable` is used; avoid editing snapshot by hand; production deploys via idempotent script or bundle, not `Database.Migrate()` at app start in multi-instance scenarios |
| **Flyway** | Versioned SQL (`V1__name.sql`), repeatable (`R__name.sql`), callbacks; checksum validation; supports many databases |
| **Liquibase** | XML/YAML/JSON/SQL changelogs, changeSets with id/author, preconditions, contexts/labels, rollback blocks |
| **DbUp** | .NET library running ordered SQL scripts once; simple, scripts-first |
| **SQL Server database projects (SSDT/SDK-style) and DACPAC** | Declarative state-based; schema compare generates diff scripts; pre/post-deployment scripts; review generated scripts for data loss (`BlockOnPossibleDataLoss`) |
| **Alembic (SQLAlchemy), Django/Rails/Laravel migrations, Prisma Migrate, Knex, TypeORM, Sequelize** | Framework-native; follow their conventions |
| **State-based (declarative) vs migration-based (imperative)** | State-based: describe desired schema; tool diffs (easy to see current state, risky for data moves/renames). Migration-based: explicit steps (precise control, accumulates history). Hybrid with baselines is common. |
| **Plain SQL scripts with a runner/CI** | Acceptable; need ordering, tracking and idempotency discipline |

## Writing migration scripts
- Idempotent where appropriate (`IF NOT EXISTS`, `CREATE OR ALTER`, `CREATE OR REPLACE`, `DROP ... IF EXISTS`) for repeatable objects (views, procedures, functions); versioned migrations for tables and data are applied exactly once and need not be idempotent but must fail safely.
- Wrap in a transaction where DDL is transactional (PostgreSQL, SQL Server, SQLite); MySQL/Oracle DDL auto-commits, so each statement must be safe on its own and the script resumable.
- Explicit names for constraints and indexes.
- Schema-qualify objects.
- Order: create parents before children; add columns nullable or with defaults before backfilling; add constraints after data is clean; create indexes after bulk loads; drop in reverse dependency order.
- Include the **down/rollback** script or a documented recovery strategy.
- Avoid environment-specific data or hard-coded secrets.
- Seed/reference data via repeatable merge-style scripts with stable keys.
- Keep long-running operations separate from quick DDL.
- Lock awareness: DDL takes locks; on busy tables, use online options, set lock timeouts (`SET LOCK_TIMEOUT`, `lock_timeout`), and run in low-traffic windows. In PostgreSQL, even a blocked `ALTER TABLE` queues behind long transactions and blocks subsequent queries.

## Safe change patterns
| Change | Safe approach |
|---|---|
| Add nullable column | Usually metadata-only, safe. Adding a NOT NULL column with default: instant in modern PostgreSQL 11+ and SQL Server (for constants, Enterprise/Azure), may rewrite/lock elsewhere (older versions, MySQL 5.7 vs 8.0 INSTANT); verify provider/version |
| Add NOT NULL | Add nullable -> backfill in batches -> add constraint (`NOT VALID`/`CHECK` then validate in PostgreSQL) -> switch to NOT NULL |
| Rename column/table | Prefer expand/contract: add new, dual-write or sync, migrate readers, remove old later. Use views/synonyms for compatibility. Pure rename breaks old application versions |
| Change data type | Add new column, backfill, swap in application, drop old; widening is safer than narrowing; check implicit conversions and index rebuilds |
| Drop column/table | Only after confirming no readers/writers (code, reports, ETL, jobs, views); first stop usage, deploy, observe, then drop in a later release; take a backup/archive of data |
| Add index on big table | Online/concurrent option, off-peak, monitor space/log/IO |
| Add foreign key | Clean orphans first; add as unvalidated (`NOT VALID`/`WITH NOCHECK` then validate, noting `WITH NOCHECK` leaves it untrusted in SQL Server until re-checked) |
| Split/merge tables | Expand/contract with data copy in batches and verification |
| Change default/collation | Review comparison/join/index consequences |
| Partitioning an existing table | Plan as a project: new partitioned table + migrate, or online partition operations where supported |

### Expand / contract (parallel change)
1. **Expand:** add new structures in a backward-compatible way (new columns/tables nullable, triggers or application dual-write).
2. **Migrate:** backfill existing data in batches; verify.
3. **Switch:** deploy application using the new structure (feature flag if useful).
4. **Contract:** after all old consumers are gone, remove old structures in a later release.
This supports zero-downtime and rolling deployments, where old and new application versions run simultaneously against the same schema. Always consider **backward compatibility between application versions and database versions**.

## Rollback strategies
- True rollback of data-changing migrations is often impossible (dropped data, merged records). Prefer **forward fixes** and design migrations so the previous application version still works with the new schema.
- Provide `Down` scripts only if tested; for destructive migrations, rollback = restore from backup/snapshot or restore archived data. Take a backup/snapshot (or point-in-time marker) immediately before risky deployments and verify restorability.
- Use transactional DDL where available so failed migrations leave no partial state. For non-transactional providers, design each step to be re-runnable.
- Feature flags decouple deployment from release.

## Data migrations
- Separate schema migrations from large data migrations when possible; run bulk backfills as controlled batch jobs with progress logging, throttling, restartability, and verification queries (counts, checksums, sampling, orphan checks).
- Be careful with long transactions, log growth, lock escalation, replication lag, and triggers firing during backfills.
- Preserve audit columns and timestamps intentionally.
- Idempotent backfill: `WHERE new_col IS NULL` style predicates and batch keys.

## Destructive changes: required evaluation
Before `DROP`, `TRUNCATE`, narrowing types, removing constraints/cascades, or irreversible data transformation, answer: what data is lost? who depends on it? is there a verified backup/archival copy? is it reversible? is the application compatible before and after? Document and obtain explicit approval. Never include silent destructive operations in "routine" migrations.

## Deployment automation
- CI: build a clean database from migrations, run integration tests, run schema drift detection (compare deployed vs expected), lint SQL, check for destructive operations and missing rollback notes.
- CD: apply migrations before/with the application per compatibility plan, with approval gates for production, backups, and post-deploy validation.
- Generate and review scripts for production rather than running ORM auto-migration blindly.
- Handle concurrent deployers with advisory/migration locks (most tools lock the history table).
- Multi-tenant per-tenant databases: orchestrate migrations across tenants with status tracking.

## Migration validation checklist
Runs on empty DB and on previous version; idempotent where required; ordering correct; no dependent object broken (views/procs/functions/ORM mappings); constraints and indexes named; data preserved (row counts/checksums); performance acceptable on production-sized data; locks/timeouts considered; rollback or recovery documented; app compatibility verified; permissions/grants included; docs/ERD updated.

## Cross-provider migration (moving to a different database)
Treat as a project: inventory objects, map types, translate SQL/procedural code (see `provider-other-rdbms.md`), migrate data with validation (row counts, checksums, sampled comparisons), replicate/cut over strategy, performance retesting (plans differ), and application changes (drivers, ORM provider, pagination/upsert syntax, case sensitivity, time zones, transaction semantics). Use provider migration tools (AWS DMS, Azure Database Migration Service, pgloader, ora2pg, SSMA) as accelerators, not as proof of correctness.
