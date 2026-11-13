# Provider Guide: Microsoft SQL Server (T-SQL)

Use only after confirming the project actually uses SQL Server. Identify the **version, edition,
compatibility level and hosting** (on-premises, Azure SQL Database, Azure SQL Managed Instance,
Amazon RDS) first; features and defaults differ.

```sql
SELECT @@VERSION;
SELECT SERVERPROPERTY('ProductVersion'), SERVERPROPERTY('Edition'), SERVERPROPERTY('EngineEdition');
SELECT name, compatibility_level, collation_name, is_read_committed_snapshot_on FROM sys.databases;
```
Compatibility level controls optimiser behaviour and T-SQL features (for example, Intelligent
Query Processing features are tied to level 140/150/160). Changing it can change plans; test first.

## T-SQL essentials
- Batches separated by `GO` (a client tool command, not T-SQL). Variables `DECLARE @x int = 1;`. Temp tables `#local`, `##global`.
- Identifiers quoted with `[brackets]` or `"quotes"` (with `QUOTED_IDENTIFIER ON`). Schema-qualify objects (`dbo.Table`, `[sales].[Order]`).
- String literals `'text'`, Unicode `N'text'` (always use `N` for `nvarchar` literals). String concatenation `+` (NULL propagates) or `CONCAT` (treats NULL as empty), `CONCAT_WS`, `STRING_AGG` (2017+), `STRING_SPLIT` (2016+; ordered output via `enable_ordinal` in 2022).
- Pagination: `ORDER BY ... OFFSET n ROWS FETCH NEXT m ROWS ONLY` (2012+) or `TOP (m)`.
- Upsert: `MERGE` (use with caution: known issues; prefer explicit `UPDATE` then `INSERT` under a transaction with `UPDLOCK, HOLDLOCK`, or `MERGE` with `HOLDLOCK`) and `OUTPUT` clause to capture changes.
- Identity: `IDENTITY(seed, increment)`; `SCOPE_IDENTITY()` (not `@@IDENTITY`) or `OUTPUT INSERTED.id`; sequences via `CREATE SEQUENCE` and `NEXT VALUE FOR`.
- Error handling: `SET XACT_ABORT ON; BEGIN TRY BEGIN TRAN ... COMMIT END TRY BEGIN CATCH IF @@TRANCOUNT > 0 ROLLBACK; THROW; END CATCH`. `THROW` is preferred over `RAISERROR`. `XACT_STATE()` for doomed transactions.
- `SET NOCOUNT ON` in procedures to reduce chatter (except where row counts are needed by clients).
- Dates: `datetime2`, `date`, `time`, `datetimeoffset`; `SYSUTCDATETIME()`, `SYSDATETIMEOFFSET()`; `DATEADD`, `DATEDIFF` (boundary counting; `DATEDIFF_BIG`), `EOMONTH`, `DATETRUNC` (2022+), `AT TIME ZONE`. Avoid `datetime`/`smalldatetime` in new designs; do not use `BETWEEN` on datetime ranges.
- `TRY_CAST`, `TRY_CONVERT`, `TRY_PARSE`; `IIF`, `CHOOSE`; `ISNULL` (type from first argument) vs `COALESCE`; `IS [NOT] DISTINCT FROM` (2022+).
- JSON: `JSON_VALUE`, `JSON_QUERY`, `OPENJSON`, `FOR JSON`, `ISJSON`; 2022+/Azure add `JSON_OBJECT`, `JSON_ARRAY`; newer versions add a native `json` type (verify availability).
- Window functions fully supported; `GROUPING SETS/ROLLUP/CUBE`.
- `APPLY` operators (`CROSS APPLY`, `OUTER APPLY`) for per-row table expressions and top-N per group.
- Recursive CTE depth default 100: `OPTION (MAXRECURSION n)`.
- Table-valued parameters (TVPs): pass sets to procedures using user-defined table types (`READONLY`); ADO.NET `SqlDbType.Structured`; efficient for batches vs many round trips.
- Temp tables vs table variables: temp tables have statistics and can be indexed and are usually better for larger sets; table variables are fine for small sets (2019+ deferred compilation improves estimates).
- Collation: affects case/accent sensitivity, comparison, and `tempdb` interaction (collation conflicts); `COLLATE DATABASE_DEFAULT` for temp tables; UTF-8 collations (`_UTF8`) in 2019+ for `varchar`.
- Dynamic SQL: `sp_executesql` with parameters; `QUOTENAME()` for identifiers.
- Avoid `sp_` prefix for user procedures; avoid `SELECT *`; avoid scalar UDFs in hot paths (see inlining in 2019+, with restrictions); avoid `NOLOCK` as a performance shortcut (dirty/missing/duplicate rows) and prefer RCSI.

## Objects and features
- **Schemas** for organisation and permissions; `dbo` default. 
- **Constraints:** PK/UQ/FK/CHECK/DEFAULT; `WITH CHECK` / trusted status (`is_not_trusted` in `sys.foreign_keys`, `sys.check_constraints`) matters for optimiser; a unique constraint allows only one NULL.
- **Computed columns** (persisted and indexable); **sparse columns**; **columnstore indexes**; **temporal tables** (system-versioned, 2016+); **Ledger** tables (2022+); **In-Memory OLTP** (memory-optimised tables; specialised); **FILESTREAM/FileTable**; **Graph tables** (2017+); **hierarchyid**; **spatial**; **XML**.
- **Indexed views** (`SCHEMABINDING`, `COUNT_BIG(*)`, unique clustered index); edition-dependent automatic matching (use `NOEXPAND` hint when needed).
- **Partitioning:** partition function + scheme; aligned indexes; `SWITCH` for fast load/archive; (available across editions in modern versions; verify).
- **Synonyms**, **sequences**, **user-defined types**, **CLR integration** (security implications).
- **Triggers:** `AFTER`/`INSTEAD OF` DML triggers fire once per statement (use `inserted`/`deleted`; handle multi-row), DDL and logon triggers. `SET NOCOUNT ON` inside. `INSTEAD OF` triggers on views.
- **Row-Level Security:** security policy with inline TVF predicate; **Dynamic Data Masking**; **Always Encrypted** (client-side encryption); **TDE**; **Auditing**; **Ledger**.
- **Full-Text Search**: catalogues, `CONTAINS`, `FREETEXT`.
- **Service Broker**, **SQL Server Agent** (jobs, schedules, alerts, operators; not available in Azure SQL Database, use Elastic Jobs/Azure Automation/Logic Apps; Managed Instance includes Agent), **Database Mail**, **linked servers** (security and performance caution), **Change Tracking**, **Change Data Capture**, **Replication**.

## Transactions and isolation
- Default READ COMMITTED with locking in on-prem; Azure SQL Database default is RCSI. Prefer enabling **READ_COMMITTED_SNAPSHOT** for OLTP (`ALTER DATABASE ... SET READ_COMMITTED_SNAPSHOT ON` requires exclusive moment; plan it) and use SNAPSHOT isolation for specific transactions; ensure tempdb version store capacity.
- Lock hints: `UPDLOCK`, `HOLDLOCK`, `ROWLOCK`, `READPAST` (queues), `TABLOCKX` (rare). `NOLOCK` only where dirty reads are acceptable and understood.
- Deadlocks: error 1205; analyse `system_health` Extended Events deadlock graph; retry the whole transaction.
- Lock escalation (about 5,000 locks per statement/object) can be controlled per table (`ALTER TABLE ... SET (LOCK_ESCALATION = ...)`); batch large modifications.
- Optimistic concurrency with `rowversion`.
- Distributed transactions via MSDTC: avoid where possible.
- Recovery models (SIMPLE/FULL/BULK_LOGGED) affect log behaviour and PITR.

## Performance and diagnostics
- **Query Store** (2016+; enabled by default in 2022 for new databases): track query/plan history, regressions, force plans, compare periods. Prefer it over ad hoc plan cache analysis.
- **Execution plans:** actual vs estimated; look at row estimate vs actual, warnings (implicit conversion, spills), Key Lookup, residual predicates, Parallelism skew; `SET STATISTICS IO, TIME ON`.
- **DMVs/DMFs:** `sys.dm_exec_requests`, `sys.dm_exec_sessions`, `sys.dm_exec_query_stats`, `sys.dm_exec_sql_text`, `sys.dm_exec_query_plan`, `sys.dm_os_wait_stats`, `sys.dm_db_index_usage_stats`, `sys.dm_db_index_physical_stats`, `sys.dm_db_missing_index_details`, `sys.dm_tran_locks`, `sys.dm_os_waiting_tasks`, `sys.dm_db_resource_stats` (Azure). Counters reset on restart; interpret over adequate windows.
- **Extended Events** for deadlocks, long queries, errors (replaces Profiler/SQL Trace).
- **Intelligent Query Processing** (by compatibility level): adaptive joins, memory grant feedback, batch mode on rowstore, table variable deferred compilation, scalar UDF inlining, parameter-sensitive plan optimisation (2022), cardinality estimation feedback. Behaviour changes can help or regress; compare using Query Store.
- **Parameter sniffing** mitigations: `OPTION (RECOMPILE)`, `OPTIMIZE FOR`, splitting procedures, Query Store forced plans, statistics maintenance.
- **Statistics:** auto-create/update; `UPDATE STATISTICS ... WITH FULLSCAN`; filtered statistics; async update option; ascending key issues mitigated by newer cardinality estimator.
- **Index maintenance:** reorganise/rebuild by fragmentation and page count; online rebuild (Enterprise/Azure) and resumable operations; `MAXDOP`; prefer targeted maintenance (Ola Hallengren scripts are a widely used community solution; evaluate).
- **Implicit conversions:** `varchar` column vs `nvarchar` parameter forces conversion on the column and a scan; keep types aligned (ORMs: configure unicode mapping).
- **tempdb** contention/spills: multiple data files, sizing, avoid excessive temp object churn.
- Use `OPTION (MAXDOP n)` and cost threshold for parallelism at the server level (DBA decision).

## Security
- Logins (server) vs users (database); prefer Windows/Entra ID auth; contained database users for portability. Use database roles (`db_datareader`, `db_datawriter`, custom roles with `GRANT EXECUTE ON SCHEMA::...`), never `sysadmin`/`db_owner` for apps. Ownership chaining enables procedure-mediated access to tables. `EXECUTE AS` clauses and `TRUSTWORTHY` risks (avoid enabling `TRUSTWORTHY`). Disable `xp_cmdshell`, Ole Automation, and unused features. Use `Encrypt=True` with trusted certificates. Use `QUOTENAME` and `sp_executesql` parameters for dynamic SQL.

## Backup and operations
- `BACKUP DATABASE ... WITH COMPRESSION, CHECKSUM`, differential, `BACKUP LOG`; `RESTORE ... WITH NORECOVERY/STOPAT`; tail-log backups; copy-only backups for ad hoc; Azure SQL Database provides automated backups/PITR/long-term retention; Managed Instance supports native backup to URL. `DBCC CHECKDB` regularly. Always Encrypted/TDE keys/certificates must be backed up separately. HA options: Always On Availability Groups, Failover Cluster Instances, log shipping, geo-replication (Azure).

## Tooling
SQL Server Management Studio (SSMS), Azure Data Studio (retiring; verify current status) / VS Code mssql extension, `sqlcmd`, `bcp`, SqlPackage (DACPAC/BACPAC), SQL Server Data Tools / SDK-style database projects, Profiler (deprecated; use Extended Events), Database Engine Tuning Advisor (use with caution), tSQLt for tests.

## Common pitfalls checklist
`SELECT *`; missing `N` prefix on Unicode literals; `datetime` rounding and `BETWEEN`; `NOT IN` with NULLs; scalar UDFs and multi-statement TVFs on large sets; `@@IDENTITY`; `MERGE` race conditions; `NOLOCK` everywhere; untrusted constraints; implicit conversion scans; heap tables without a clear reason; random GUID clustered keys; missing `SET XACT_ABORT ON`; huge single-transaction modifications; log growth under FULL recovery with no log backups; RCSI not considered; auto-close/auto-shrink enabled; `sp_` prefix.
