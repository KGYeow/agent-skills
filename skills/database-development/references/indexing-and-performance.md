# Indexing and Query Performance

**Measure first.** Optimise with evidence: the query text and parameters, the schema and
indexes, data volume and distribution, the execution plan, and runtime metrics. Without them,
label recommendations as hypotheses to test.

## Index fundamentals
An index is a redundant, ordered (or hashed/inverted) structure that speeds particular access paths at the cost of storage, write overhead, maintenance and plan complexity. Do not index every column; do not add an index without a query it serves.

### Index types
| Type | Description | Providers |
|---|---|---|
| **Clustered / index-organised** | Table rows stored in key order; one per table | SQL Server clustered index; MySQL InnoDB (primary key is clustered; secondary indexes store the PK); Oracle IOT (optional); SQLite `WITHOUT ROWID`; PostgreSQL has none (heap tables; `CLUSTER` is a one-time reorder) |
| **Nonclustered / secondary B-tree** | Separate sorted structure with pointers to rows (or to PK) | All |
| **Unique** | Enforces uniqueness | All |
| **Composite** | Multiple key columns; order matters | All |
| **Covering** | Contains all columns needed so no table lookup is required | SQL Server `INCLUDE`, PostgreSQL 11+ `INCLUDE`, MySQL (via composite keys), Oracle (composite) |
| **Filtered / partial** | Indexes a subset of rows | SQL Server filtered index, PostgreSQL partial index, SQLite partial index; MySQL has none (use generated columns); Oracle via function-based tricks |
| **Expression / function-based** | Index on computed value | PostgreSQL, Oracle, SQLite, MySQL 8.0.13+ functional indexes; SQL Server via indexed computed columns |
| **Full-text** | Linguistic text search | SQL Server Full-Text, PostgreSQL `tsvector` + GIN, MySQL FULLTEXT, Oracle Text, SQLite FTS5 |
| **Spatial** | Geometry/geography | SQL Server spatial, PostGIS (GiST), MySQL SPATIAL, Oracle Spatial |
| **Columnstore** | Column-oriented compressed storage for analytics | SQL Server clustered/nonclustered columnstore; Oracle In-Memory; others via columnar engines |
| **Hash / bitmap** | Equality-only / low-cardinality analytics | PostgreSQL hash, Oracle bitmap (OLAP), SQL Server memory-optimised hash |
| **GIN / GiST / SP-GiST / BRIN** | PostgreSQL specialised: GIN (JSONB, arrays, full-text), GiST (ranges, geometry), BRIN (very large naturally ordered tables, tiny) | PostgreSQL |
| **Trigram / similarity** | Fast `LIKE '%x%'` | PostgreSQL `pg_trgm` |

### Designing indexes
1. List the important queries and workloads (frequency x cost), including joins, filters, sorts, groupings and constraints.
2. **Key column order:** equality predicates first, then range/inequality, then sort columns, subject to selectivity and reuse. The leading column must be used in the predicate for a seek (the "leftmost prefix" rule). One composite index can serve several queries sharing a prefix.
3. **Selectivity / cardinality:** high-selectivity columns benefit most; low-cardinality columns alone (booleans, status) are poor leading keys, but are useful as part of a composite or as a partial/filtered index of the rare value.
4. **Covering:** add `INCLUDE` columns (or extra keys) to avoid lookups for hot, narrow queries; do not include wide columns indiscriminately.
5. **Clustered key choice** (SQL Server/InnoDB): narrow, static, unique, ever-increasing is ideal; random GUIDs fragment; the clustered key is copied into every nonclustered index, so width multiplies.
6. **Foreign keys:** index them for joins and parent-delete checks (unless the table is tiny or the FK is covered by a composite prefix).
7. **Sorting/grouping:** an index matching `ORDER BY`/`GROUP BY` order avoids sorts.
8. **Unique business constraints** deserve unique indexes/constraints.
9. **Maintenance cost:** each index slows INSERT/UPDATE/DELETE, increases storage, log volume, backups; update-heavy columns make poor index keys.
10. **Find redundant indexes:** an index whose keys are a left-prefix of another (and no uniqueness difference) is usually removable; verify via usage statistics over a representative period before dropping (SQL Server `sys.dm_db_index_usage_stats` resets on restart; PostgreSQL `pg_stat_user_indexes`; MySQL `sys.schema_unused_indexes`/invisible indexes to test safely; Oracle index monitoring/`DBA_HIST_SQL_PLAN`).
11. **Missing-index suggestions** (SQL Server DMVs/plan hints, cloud advisors) are hints; consolidate with existing indexes, verify write cost, and do not apply blindly.
12. **Online operations:** create/rebuild with online options where supported (SQL Server `ONLINE = ON` on Enterprise/Azure; PostgreSQL `CREATE INDEX CONCURRENTLY`; MySQL online DDL; Oracle `ONLINE`). Test lock behaviour on large tables.

### Fragmentation and maintenance
- Index fragmentation matters mostly for scans on rotational storage and for page density; on SSD/cloud its impact is often small. Rebuilding on a fixed schedule for all indexes is not a best practice by itself.
- Common guidance (heuristic, verify): consider reorganise at moderate fragmentation and rebuild at high fragmentation for indexes with enough pages (SQL Server thresholds often cited as ~5-30% reorganise, >30% rebuild, ignore tiny indexes under ~1000 pages). **Statistics updates often matter more than rebuilds.**
- PostgreSQL: bloat is handled by (auto)vacuum; `REINDEX CONCURRENTLY` for bloated indexes; MySQL `OPTIMIZE TABLE`/online DDL rarely; Oracle `ALTER INDEX ... REBUILD` rarely needed for B-tree.
- Fill factor: lower for heavy random inserts/updates on mid-tree pages to reduce page splits; default otherwise.

## Statistics and the optimiser
- The cost-based optimiser relies on statistics (histograms, distinct counts, density) to estimate **cardinality**. Bad estimates cause bad plans (wrong join type, memory grants, scans vs seeks).
- Keep statistics fresh: auto-update is usually enabled (SQL Server auto update statistics with thresholds; PostgreSQL autovacuum `ANALYZE`; MySQL persistent stats `ANALYZE TABLE`; Oracle automatic stats gathering `DBMS_STATS`). Large skewed tables may need manual/full-scan updates or filtered/extended statistics (multi-column statistics: PostgreSQL `CREATE STATISTICS`, SQL Server multi-column stats, Oracle extended stats).
- **Plan caching and parameter sniffing:** the first parameter values compile the cached plan; skewed data makes it bad for other values. Mitigations (SQL Server): `OPTION (RECOMPILE)`, `OPTIMIZE FOR`, local variable trick (use sparingly), query splitting, plan guides/Query Store forcing, SQL Server 2022 parameter-sensitive plan optimisation, statistics improvements. PostgreSQL uses custom vs generic plans for prepared statements (`plan_cache_mode`); Oracle adaptive cursor sharing and bind peeking; MySQL has no plan cache (reoptimised each execution).
- Hints and plan forcing are a last resort: they freeze behaviour as data changes; document and review them.

## Reading execution plans
- **Estimated plan:** compile-time estimates, query not executed. **Actual plan:** includes runtime row counts, executions, memory, waits (executes the query; for data-modifying statements run in a rolled-back transaction in non-production, or avoid).
- Provider tools: SQL Server (Include Actual Execution Plan, `SET STATISTICS IO, TIME ON`, `SET SHOWPLAN_XML`, Query Store plans, Live Query Statistics); PostgreSQL `EXPLAIN (ANALYZE, BUFFERS, VERBOSE, SETTINGS)`; MySQL `EXPLAIN`, `EXPLAIN ANALYZE` (8.0.18+), `EXPLAIN FORMAT=TREE/JSON`; MariaDB `ANALYZE` and `EXPLAIN`; Oracle `EXPLAIN PLAN`, `DBMS_XPLAN.DISPLAY_CURSOR` with `GATHER_PLAN_STATISTICS`, SQL Monitor (licensed); SQLite `EXPLAIN QUERY PLAN`.
- Look for: **estimated vs actual rows** (large mismatch = statistics/skew/parameter problem), scans on large tables where seeks are expected, key/RID lookups repeated many times, expensive sorts and hash spills to disk (tempdb/work_mem), nested loops with huge outer input, implicit conversion warnings, missing index hints, non-sargable predicates, parallelism skew, row goals, large memory grants, spools, and the highest-cost operators by actual time/IO (percentages are estimates and can mislead).
- **Operators:** table/index scan (reads everything), seek/index range scan (uses tree to jump), lookup (fetch extra columns), nested loop join (small outer, indexed inner), hash join (large unsorted inputs, memory), merge join (sorted inputs), sort, aggregate (stream/hash), spool.
- Scans are not inherently wrong (small tables, high-percentage reads).

## Sargability and predicate design
Make predicates able to use an index (search-argument-able):
- Keep the indexed column bare: `col >= @a AND col < @b` instead of `YEAR(col) = 2024`, `col + 1 = 5`, `COALESCE(col, x) = y`, `CAST(col AS ...) = ...`, `UPPER(col) = ...` (unless a functional index or case-insensitive collation exists).
- Match types (no implicit conversion on the column side).
- Leading wildcard `LIKE '%x'` is non-sargable.
- `OR` across different columns may prevent index use: consider `UNION ALL` or separate indexes (index merge).
- `IN`/`EXISTS` vs join: optimisers often convert; verify.
- "Catch-all" optional-parameter queries (`WHERE (@a IS NULL OR col = @a)`) produce poor shared plans: use dynamic SQL (parameterised), `OPTION (RECOMPILE)`, or separate queries.
- Push filters before joins/aggregation; select only needed columns/rows.
- Avoid scalar functions on large sets; use set-based joins.
- Prefer keyset pagination over deep offsets.
- Avoid `DISTINCT` as a bandage for fan-out; fix the join.
- Avoid ORDER BY on large unindexed sets without a LIMIT/TOP.

## Diagnosing slow queries (method)
1. **Define the symptom and target:** which query/endpoint, how slow, how often, under what load, since when, what changed (data growth, deployment, statistics, plan change, parameter values).
2. **Capture evidence:** exact SQL and parameters; plan (actual if possible); IO/time statistics; wait types/blocking; row counts; existing indexes; stats age.
3. **Identify the real bottleneck:** CPU (compute-heavy plan), IO (scans, lookups, spills), memory (grants), blocking/locks, network/round trips (N+1, chatty), plan regression, parameter sniffing, bad estimates, too-large result sets, contention on tempdb/log, or application-side issues (connection pool exhaustion, serialisation).
4. **Form hypotheses; compare alternatives:** query rewrite, index, statistics, schema change, caching, partitioning, batching, configuration.
5. **Apply the least invasive effective change.**
6. **Validate correctness:** results identical (compare checksums/row counts/EXCEPT on both versions).
7. **Measure improvement:** before/after duration, logical reads/buffers, CPU, plan shape, under realistic data volume and concurrency, including cold vs warm cache.
8. **Check side effects:** write overhead, other queries, storage, plan stability.
9. **Document** the cause and the fix.

## Provider diagnostics (not interchangeable)
| Provider | Tools |
|---|---|
| **SQL Server** | Query Store (2016+; regressions, forced plans, runtime stats), execution plans, `SET STATISTICS IO/TIME`, DMVs (`sys.dm_exec_query_stats`, `sys.dm_exec_requests`, `sys.dm_os_wait_stats`, `sys.dm_db_index_usage_stats`, `sys.dm_db_missing_index_*`, `sys.dm_tran_locks`), Extended Events (`system_health` deadlock graphs), Activity Monitor, Database Engine Tuning Advisor, Intelligent Query Processing features by compatibility level |
| **PostgreSQL** | `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements`, `pg_stat_activity`, `pg_stat_user_tables/indexes`, `pg_locks`, `auto_explain`, `log_min_duration_statement`, `pgBadger`, `pg_stat_io` (16+) |
| **MySQL / MariaDB** | `EXPLAIN [ANALYZE]`, slow query log, Performance Schema, `sys` schema, `SHOW ENGINE INNODB STATUS`, `SHOW PROCESSLIST`, optimizer trace |
| **Oracle** | `EXPLAIN PLAN`, `DBMS_XPLAN`, AWR/ASH/ADDM (Diagnostics Pack licence), `V$SQL`, `V$SESSION`, SQL Trace/TKPROF, SQL Tuning Advisor (licence) |
| **SQLite** | `EXPLAIN QUERY PLAN`, `ANALYZE`, `PRAGMA` settings (`journal_mode=WAL`, `synchronous`, `cache_size`) |
Do not assume features are installed/enabled/licensed; check.

## Common causes and fixes (hypotheses to verify)
| Symptom | Likely causes | Fix directions |
|---|---|---|
| Full scans on large table | Missing/unusable index, non-sargable predicate, implicit conversion | Index aligned with predicate; rewrite predicate; fix types |
| Many lookups | Non-covering index with many rows | Covering/INCLUDE; narrower projection |
| Plan good for some values, bad for others | Parameter sniffing, skewed data | Recompile, statistics, split queries, plan forcing as last resort |
| Estimates wildly off | Stale/missing stats, correlation, table variables/multi-statement TVFs, complex expressions | Update stats, multi-column stats, temp tables, simplify |
| Slow sorts/spills | Missing ordered index, large memory grant skew | Index to support order, reduce rows early |
| Slow after data growth | Index selectivity change, no partition/archiving, stats | Re-evaluate indexes, retention |
| Blocking/deadlocks | Long transactions, scans locking, lock ordering | Shorter transactions, indexes, RCSI/MVCC, retry (see concurrency reference) |
| N+1 pattern | ORM lazy loading | Eager load / join / batch queries |
| High CPU with many similar queries | Ad hoc SQL without parameters causing plan cache bloat | Parameterise; optimise-for-ad-hoc settings |
| Slow writes | Too many indexes, triggers, FK checks, log throughput | Remove unused indexes, batch, set-based, review triggers |
| Slow aggregate reports on OLTP | Wrong workload shape | Summary tables, columnstore, replica, warehouse |

## Configuration and resources
Consider memory (buffer pool/shared_buffers/innodb_buffer_pool_size), tempdb/temp files, storage IOPS/latency, log placement, parallelism settings (MAXDOP, cost threshold), connection limits, autovacuum, isolation settings. Configuration changes are DBA/infrastructure-level and affect everything; recommend with evidence and involve the DBA.

## Application-side performance
Reduce round trips (batch, table-valued parameters/array parameters), select only needed columns, paginate, cache stable reference data, size connection pools, avoid chatty loops, stream large results, set command timeouts. See `orm-and-application-integration.md`.
