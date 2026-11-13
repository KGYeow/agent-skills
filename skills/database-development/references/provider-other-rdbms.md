# Provider Guide: PostgreSQL, MySQL/MariaDB, Oracle, SQLite, and Cross-Provider Translation

Confirm the actual provider, **major version** and hosting (managed service, container,
on-premises) before giving provider-specific SQL. Verify version-specific features against
the official documentation of the installed version; the version notes below are guidance and may be outdated.

## PostgreSQL
**Identify:** `SELECT version();` `SHOW server_version;` `\conninfo`.
- **Language:** SQL plus PL/pgSQL (default procedural language), also PL/Python, PL/Perl, SQL-language functions. `FUNCTION` and (since 11) `PROCEDURE` (`CALL`; transaction control inside procedures). `DO` blocks for anonymous code.
- **Features:** schemas (`search_path`; schema-qualify in privileged code), rich types (arrays, ranges/multiranges, `jsonb`, `hstore`, enums, composite types, domains, network types, `uuid`, `tsvector`), generated columns (12+), identity columns (10+), table inheritance (rarely), declarative partitioning (10+), foreign data wrappers, logical and streaming replication, extensions (`pg_trgm`, `PostGIS`, `pgcrypto`, `pg_stat_statements`, `pgvector`, `TimescaleDB`, `citext`), `LISTEN/NOTIFY`, advisory locks, `LATERAL`, `FILTER` aggregates, `DISTINCT ON`, `RETURNING`, `INSERT ... ON CONFLICT`, `MERGE` (15+), `COPY`, `CREATE INDEX CONCURRENTLY`, `ALTER TABLE ... NOT VALID` + `VALIDATE CONSTRAINT`, exclusion constraints, `GENERATED ALWAYS AS IDENTITY`, row-level security.
- **MVCC:** updates create new row versions; dead tuples cleaned by (auto)vacuum; long transactions and idle-in-transaction sessions cause bloat and block cleanup; transaction ID wraparound is monitored by vacuum; `VACUUM (ANALYZE)`; `VACUUM FULL` locks the table exclusively. HOT updates benefit from fill factor and not updating indexed columns.
- **Indexes:** B-tree (default), Hash, GIN (jsonb, arrays, full-text), GiST (ranges, geometry, trigram), SP-GiST, BRIN (very large append-ordered tables), covering `INCLUDE` (11+), partial, expression, multi-column. Indexes on foreign keys are **not** created automatically.
- **Performance:** `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, `auto_explain`, `pg_stat_user_tables/indexes`, `pg_locks`, `pg_stat_activity`, `log_min_duration_statement`. Key settings (DBA): `shared_buffers`, `work_mem`, `maintenance_work_mem`, `effective_cache_size`, `max_connections` (use a pooler such as PgBouncer for many clients), autovacuum parameters, `random_page_cost` for SSDs.
- **Transactions:** default READ COMMITTED; a failed statement aborts the transaction until rollback/savepoint; DDL is transactional; `SERIALIZABLE` may throw `40001` (retry).
- **Data types notes:** `text` and `varchar(n)` perform the same; `timestamptz` for instants (stored as UTC); `numeric` for exact values; `bigint` identity; `serial` is legacy (prefer identity); case-folding unquoted identifiers to lower-case; avoid quoted mixed-case names; `boolean` native; `bytea`, `uuid` (`gen_random_uuid()` built in 13+, UUIDv7 in newer versions; verify).
- **Security:** `pg_hba.conf` controls host/auth; SCRAM-SHA-256; roles (users and groups are roles); `GRANT`/`REVOKE`; default privileges; RLS with `FORCE ROW LEVEL SECURITY`; `SECURITY DEFINER` functions must set `search_path`; revoke `CREATE` on `public` schema (default changed in 15); `pgaudit`.
- **Backup:** `pg_dump/pg_restore`, `pg_basebackup`, WAL archiving for PITR (pgBackRest, Barman, WAL-G), `pg_upgrade` for major versions; replication slots retain WAL (monitor).
- **Tools:** `psql`, pgAdmin, DBeaver, `pg_stat_statements`, `pgbadger`.

## MySQL
**Identify:** `SELECT VERSION();` and `SHOW VARIABLES LIKE 'version%';` (also distinguishes MariaDB).
- **Engines:** InnoDB (default; transactional, row-level locking, MVCC, clustered primary key); MyISAM (non-transactional; avoid for important data); Memory; NDB (cluster).
- **Language:** stored procedures/functions/triggers/events (`DELIMITER` client command), `SIGNAL` for errors, handlers; limited compared to PL/SQL or PL/pgSQL; Event Scheduler for jobs (`event_scheduler` must be on).
- **Features:** window functions and CTEs (8.0+), `JSON` type with generated column indexing, functional indexes (8.0.13+), invisible indexes (8.0, test dropping safely), descending indexes (8.0), `INSERT ... ON DUPLICATE KEY UPDATE`, `LIMIT/OFFSET`, `GROUP_CONCAT`, `WITH ROLLUP`, `LATERAL` (8.0.14+), instant `ADD COLUMN` (8.0), online DDL (algorithm `INPLACE/INSTANT`), `EXPLAIN ANALYZE` (8.0.18+), `CHECK` constraints enforced (8.0.16+), Group Replication / InnoDB Cluster, read replicas.
- **No** sequences (use `AUTO_INCREMENT`), no `FULL OUTER JOIN` (emulate with `UNION`), no partial indexes, no `RETURNING` clause in MySQL (MariaDB has it for INSERT/DELETE), limited `MERGE`.
- **Character set/collation:** use `utf8mb4` (never legacy `utf8`/`utf8mb3`); 8.0 default `utf8mb4_0900_ai_ci`; MariaDB defaults differ; case-insensitive collations affect uniqueness and comparisons; index prefix length limits (3072 bytes with DYNAMIC row format).
- **SQL mode:** enable strict modes (`STRICT_TRANS_TABLES`, `ONLY_FULL_GROUP_BY`, `NO_ZERO_DATE`, `ERROR_FOR_DIVISION_BY_ZERO`) to avoid silent truncation and ambiguous grouping; behaviour differs when disabled.
- **Locking:** REPEATABLE READ default with gap/next-key locks; `READ COMMITTED` reduces gap locks; `SELECT ... FOR UPDATE [SKIP LOCKED | NOWAIT]` (8.0); deadlock info via `SHOW ENGINE INNODB STATUS`; DDL implicitly commits; metadata locks can stall behind long transactions.
- **Clustered index implication:** secondary indexes include the primary key columns; keep the PK narrow; random UUID PKs fragment (use ordered UUIDs or `BINARY(16)` with `UUID_TO_BIN(uuid, 1)`).
- **Timestamps:** `TIMESTAMP` is converted to UTC with session time zone and had a 2038 limit (extended in newer releases; verify); `DATETIME` is stored as-is.
- **Performance:** `EXPLAIN`, slow query log, Performance Schema and `sys` schema, `ANALYZE TABLE`, histogram statistics (8.0), buffer pool sizing (`innodb_buffer_pool_size`), `innodb_flush_log_at_trx_commit`.
- **Security:** accounts are `user@host`; roles (8.0); `caching_sha2_password`; `require_secure_transport`; restrict `FILE` privilege and `LOAD DATA LOCAL`; MySQL has no native row-level security (use views/definer procedures).
- **Backup:** `mysqldump`/`mysqlpump`, MySQL Shell dump utilities, Percona XtraBackup / MySQL Enterprise Backup, binary logs for PITR.

## MariaDB
MySQL fork with divergent features; do not assume MySQL and MariaDB are interchangeable beyond basics.
- Sequences (10.3+), `RETURNING` for INSERT/DELETE (10.5+), system-versioned tables (10.3+), `UUID` data type (10.7+), `INTERSECT/EXCEPT` (10.3+), Oracle compatibility mode (`sql_mode=ORACLE`), Galera Cluster, ColumnStore engine, Aria/Spider engines, `JSON` as an alias of `LONGTEXT` with validation (not binary JSON like MySQL), different optimiser and `EXPLAIN` output, `ANALYZE FORMAT=JSON`, `CHECK` enforced (10.2.1+), differences in window function/CTE version timing, thread pool options. Tools and replication compatibility with MySQL vary by version; test.

## Oracle Database
**Identify:** `SELECT * FROM v$version;` `SELECT banner_full FROM v$version;` (edition and licensing options matter: Diagnostics/Tuning Packs, Partitioning, Advanced Security, etc. are separately licensed; do not recommend licensed features without noting it).
- **Language:** PL/SQL (packages, procedures, functions, triggers, types, `BULK COLLECT`/`FORALL`, exception blocks, autonomous transactions), SQL*Plus / SQLcl.
- **Differences:** empty string is NULL in `VARCHAR2`; `DUAL` table for scalar selects; `ROWNUM` and (12c+) `FETCH FIRST n ROWS ONLY`/`OFFSET`; `MINUS` instead of `EXCEPT`; `NVL`, `NVL2`, `DECODE` (use `CASE`/`COALESCE`); `||` concatenation; `DATE` includes time; `TO_DATE/TO_CHAR/TO_TIMESTAMP` with NLS settings; sequences (`seq.NEXTVAL`) plus identity columns (12c+); `MERGE`; `CONNECT BY` hierarchical queries (plus recursive `WITH`); `LISTAGG`; `RETURNING INTO`; `+` outer-join legacy syntax (avoid); identifiers upper-cased unless quoted; 128-byte identifier limit (12.2+; 30 earlier); no `BOOLEAN` SQL type before 23ai; `VARCHAR2(4000)` limit unless extended (`MAX_STRING_SIZE`).
- **Concurrency:** statement-level read consistency via undo; readers do not block writers; `ORA-01555` snapshot too old, `ORA-00060` deadlock; `SELECT ... FOR UPDATE [NOWAIT | SKIP LOCKED]`; DDL commits implicitly; Flashback Query/Table.
- **Architecture:** schemas = users; tablespaces; multitenant CDB/PDB (12c+); RAC, Data Guard; Exadata features.
- **Performance:** `EXPLAIN PLAN`, `DBMS_XPLAN.DISPLAY_CURSOR(format => 'ALLSTATS LAST')`, bind variables and cursor sharing, adaptive plans, SQL Plan Management baselines, AWR/ASH/ADDM (licensed), `DBMS_STATS` for statistics, hints (use sparingly), partitioning (licensed option), materialized views with query rewrite, bitmap indexes for analytics (avoid on OLTP).
- **Security:** roles/privileges, profiles, Virtual Private Database, Transparent Data Encryption, Unified Auditing, `DBMS_ASSERT` for dynamic SQL, definer vs invoker rights (`AUTHID`).
- **Backup:** RMAN, Data Pump (`expdp/impdp`), Flashback, Data Guard.

## SQLite
**Identify:** `SELECT sqlite_version();`.
- Embedded, serverless, single file; excellent for local apps, tests of simple logic, mobile, edge, and small tools. Not for high write concurrency or networked multi-client access.
- **Type affinity:** dynamic typing; column types are advisory unless `STRICT` tables (3.37+); no true date types (store ISO-8601 text, Unix integers or Julian reals); boolean as 0/1; `INTEGER PRIMARY KEY` is the rowid alias; `AUTOINCREMENT` rarely needed.
- **Foreign keys are off by default per connection:** run `PRAGMA foreign_keys = ON;` for every connection.
- **Concurrency:** one writer at a time; WAL mode (`PRAGMA journal_mode=WAL;`) lets readers coexist with a writer; set `busy_timeout`; use `BEGIN IMMEDIATE` for write transactions; synchronous settings trade durability and speed.
- **Features:** CTEs and window functions (3.25+), `UPSERT` (`ON CONFLICT`, 3.24+), `RETURNING` (3.35+), partial and expression indexes, JSON1 functions, FTS5 full-text, generated columns (3.31+), limited `ALTER TABLE` (rename; drop column 3.35+; other changes require table rebuild), no stored procedures, no `RIGHT/FULL OUTER JOIN` before 3.39.
- **Using SQLite as a test substitute for another provider** hides differences (types, locking, SQL dialect, collation, constraints, case sensitivity, JSON, time zones). Prefer the real engine in a container for tests that matter.
- Backup using the online backup API or `VACUUM INTO`; do not copy a live database file blindly.

## Other relational systems (brief)
IBM Db2, SAP HANA, Teradata, Snowflake, BigQuery, Amazon Redshift, Azure Synapse, CockroachDB, YugabyteDB, TiDB, SingleStore, Firebird, H2/HSQLDB/Derby (embedded Java). Identify dialect, concurrency model, constraint enforcement (several cloud warehouses treat PK/FK as informational and do not enforce them), distribution/sort key concepts, pricing-driven query design, and what is not supported. Consult the vendor documentation rather than assuming.

## NoSQL notes for application integrators
- **MongoDB:** model around access patterns; embed vs reference; schema validation (`$jsonSchema`); indexes (compound, partial, TTL, text, geospatial); multi-document transactions exist but cost performance; aggregation pipeline; replica sets and sharding with shard key choice being critical; avoid unbounded arrays; ensure authentication and TLS are enabled.
- **Redis:** in-memory data structures; persistence options (RDB/AOF) are not equivalent to a durable database by default; set TTLs and eviction policies; protect with authentication/ACLs/TLS and never expose publicly; use for cache, sessions, rate limits, queues, locks (with care).
- **Cassandra:** query-driven modelling, partition keys and clustering columns, denormalised tables per query, tunable consistency, avoid large partitions and tombstone-heavy patterns, no joins or ad hoc filtering.
- **Neo4j:** property graph; Cypher; model relationships explicitly; index node properties used for lookup; avoid supernodes.
- **DynamoDB / Cosmos DB / others:** partition key design and cost models dominate; follow vendor guidance.

## Comparison reference (verify per version)
| Topic | SQL Server | PostgreSQL | MySQL / MariaDB | Oracle | SQLite |
|---|---|---|---|---|---|
| Pagination | `OFFSET..FETCH`, `TOP` | `LIMIT/OFFSET`, `FETCH FIRST` | `LIMIT/OFFSET` | `FETCH FIRST` (12c+), `ROWNUM` | `LIMIT/OFFSET` |
| Auto key | `IDENTITY`, sequence | identity, sequence | `AUTO_INCREMENT` (MariaDB sequences) | identity (12c+), sequence | `INTEGER PRIMARY KEY` |
| Upsert | `MERGE` / update+insert | `ON CONFLICT`, `MERGE` (15+) | `ON DUPLICATE KEY UPDATE` | `MERGE` | `ON CONFLICT` |
| Return affected rows | `OUTPUT` | `RETURNING` | none (MariaDB partial) | `RETURNING INTO` | `RETURNING` (3.35+) |
| String concat | `+`, `CONCAT` | `||`, `CONCAT` | `CONCAT` (`||` is OR unless `PIPES_AS_CONCAT`) | `||` | `||` |
| String aggregate | `STRING_AGG` | `STRING_AGG` | `GROUP_CONCAT` | `LISTAGG` | `GROUP_CONCAT` |
| Current UTC time | `SYSUTCDATETIME()` | `now()` (timestamptz) / `timezone('utc', now())` | `UTC_TIMESTAMP()` | `SYS_EXTRACT_UTC(SYSTIMESTAMP)` | `datetime('now')` |
| Date add | `DATEADD` | `+ interval` | `DATE_ADD` / `+ INTERVAL` | `+ INTERVAL`, `ADD_MONTHS` | `date(x,'+1 day')` |
| Null function | `ISNULL`, `COALESCE` | `COALESCE` | `IFNULL`, `COALESCE` | `NVL`, `COALESCE` | `IFNULL`, `COALESCE` |
| Set difference | `EXCEPT` | `EXCEPT` | `EXCEPT` (8.0.31+/MariaDB 10.3+) | `MINUS` | `EXCEPT` |
| Boolean | `bit` | `boolean` | `TINYINT(1)`/`BOOLEAN` | `NUMBER(1)` (23ai has boolean) | 0/1 |
| Full outer join | yes | yes | no (emulate) | yes | 3.39+ |
| Procedural language | T-SQL | PL/pgSQL etc. | stored program SQL | PL/SQL | none |
| Quoting identifiers | `[x]` / `"x"` | `"x"` | `` `x` `` | `"x"` | `"x"`/`[x]`/`` `x` `` |
| Case folding of unquoted names | preserved | lower | OS/config dependent | upper | preserved |
| Default isolation | READ COMMITTED (RCSI in Azure) | READ COMMITTED | REPEATABLE READ | READ COMMITTED | serializable-like |
| DDL transactional | yes | yes | no | no | yes |
| Empty string = NULL | no | no | no | **yes** | no |
| Partial/filtered index | yes | yes | no | workaround | yes |

## Translating SQL or migrating between providers
Never assume SQL transfers unmodified. Process:
1. **Inventory** objects: tables, types, constraints, indexes, views, procedures, functions, triggers, jobs, sequences, users/roles, extensions, linked servers/database links, scheduled tasks, ETL, reports, application SQL, ORM provider code.
2. **Map data types** (e.g. `nvarchar`->`text/varchar`, `datetime2`->`timestamp`, `bit`->`boolean`, `uniqueidentifier`->`uuid`, `money`->`numeric(19,4)`, `varchar2/number`->`varchar/numeric`); check precision, ranges, Unicode, collation, time zone semantics and default values.
3. **Translate syntax and semantics:** pagination, upsert, identity/sequence, date functions, string functions and concatenation with NULL, NULL ordering, case sensitivity/collation, integer division, boolean handling, JSON functions, window/aggregate availability, CTE recursion keywords, temp tables, error handling and transaction control, dynamic SQL, quoting and identifier case.
4. **Procedural code:** T-SQL <-> PL/pgSQL <-> PL/SQL <-> MySQL stored programs often needs a rewrite, not a mechanical conversion. Consider moving logic to the application when portability is a goal.
5. **Concurrency/isolation:** locking vs MVCC changes behaviour (blocking, deadlocks, phantom behaviour); retest transaction logic and retry strategies.
6. **Indexes/performance:** different index types and optimisers produce different plans; re-index and re-tune.
7. **Identity/sequence values:** preserve key values and reseed sequences after load.
8. **Security:** users, roles, permissions, encryption, auditing do not map one-to-one.
9. **Data migration:** extract/load with correct encoding, nulls, dates/time zones, and large objects; reconcile counts, sums, hashes and samples; plan cutover (dual-run, CDC replication, freeze window) and rollback.
10. **Tooling:** AWS DMS/SCT, Azure DMS/SSMA, pgloader, ora2pg, `mysql` migration tools help automate; review their output, they miss semantics.
11. **Test:** run the full automated test suite and performance tests on the target provider.
Report what is automatically convertible, what needs manual rewrite, and what is unsupported.
