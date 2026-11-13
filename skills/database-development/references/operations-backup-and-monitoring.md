# Operations: Backup, Recovery, Maintenance and Monitoring

## Developer vs DBA/infrastructure responsibilities
| Typically developer | Typically DBA / platform |
|---|---|
| Schema design, queries, indexes for workloads, migrations, test data, data-access code, documenting data retention needs, supplying RPO/RTO requirements, analysing slow queries | Backup/restore design and testing, HA/DR, patching, capacity/storage, configuration and resource governance, security hardening, monitoring/alerting infrastructure, production access, licensing |
Escalate to a DBA/infrastructure when a task involves: backup/restore operations on production, server/instance settings, recovery models, HA/replication/failover, storage or log growth emergencies, patching/upgrades, corruption, permissions at server level, large-scale re-indexing in production, or anything that could cause outage or irreversible data loss. In small teams the developer may do these, but still apply the same care. Make the escalation explicit rather than silently attempting it.

## Backup types and concepts
| Concept | Notes |
|---|---|
| **Full backup** | Complete copy at a point in time; baseline for restores |
| **Differential** | Changes since last full (SQL Server, Oracle level-1 cumulative); faster restore than many logs |
| **Incremental** | Changes since last backup of any level (Oracle RMAN incremental, MySQL binary logs/xtrabackup incrementals) |
| **Transaction log / WAL / binlog backups** | Continuous log capture enabling **point-in-time recovery (PITR)**: SQL Server log backups (FULL/BULK_LOGGED recovery model), PostgreSQL WAL archiving (`pg_basebackup`, pgBackRest, Barman, WAL-G), MySQL binary logs, Oracle archived redo logs |
| **Logical backup** | SQL dump (`pg_dump`, `mysqldump`, `expdp`, BACPAC): portable and selective; slower restore at scale; not PITR by itself |
| **Snapshot / storage-level** | Fast, needs application consistency (VSS for SQL Server, `pg_backup_start`/quiesce); verify consistency |
| **Managed service backups** | Cloud automated backups + PITR windows; know retention, region, restore time, and what is excluded |
Recovery models and settings matter: e.g. SQL Server SIMPLE recovery has no log backups/PITR; FULL requires regular log backups (otherwise the log grows indefinitely). SQLite: copy via the backup API or `VACUUM INTO`; do not copy a live file with an open WAL naively.

## Objectives
- **RPO (Recovery Point Objective):** maximum acceptable data loss (time). Drives backup/log/replication frequency.
- **RTO (Recovery Time Objective):** maximum acceptable downtime. Drives restore method, HA, and automation.
- Get these from the business; do not assume. Design backup frequency, retention, storage location (off-site/immutable, separate failure domain), encryption, and access accordingly.
- Follow the **3-2-1** principle (3 copies, 2 media types, 1 off-site), plus immutability/air-gapped copies for ransomware resilience.
- **HA/replication is not backup:** it replicates corruption and accidental deletes.

## Validation and recovery testing
- A backup that has not been restored is not proven. Do not assume a backup file guarantees recoverability.
- Verify backups (`RESTORE VERIFYONLY` is a weak check; a real restore test is stronger; `pg_verifybackup`, checksum verification, RMAN `VALIDATE`), restore regularly to a test environment, run integrity checks on the restored copy, and measure actual restore time against RTO.
- Document and rehearse runbooks: full restore, PITR to a timestamp/LSN, single-table or object recovery (often needs restoring to a side copy then copying data back), tail-log backup before restore, cross-region restore, restoring after a bad migration.
- Test restoring encrypted backups and key availability (TDE certificate/keys must be backed up separately).
- Monitor backup job success and age; alert on failure or missing backups.

## Maintenance
- **Statistics:** keep up to date (auto + targeted manual for large or skewed tables).
- **Integrity checks:** `DBCC CHECKDB` (SQL Server), `pg_amcheck`/data checksums (PostgreSQL), `CHECK TABLE` (MySQL), RMAN validate / DBVERIFY (Oracle), `PRAGMA integrity_check` (SQLite); schedule and review output; corruption response is a DBA/Microsoft-support-level process (restore from backup preferred over repair options that lose data).
- **Index maintenance:** driven by measured need (see `indexing-and-performance.md`), using online operations and off-peak windows; avoid blanket rebuilds.
- **Space management:** monitor data/log/tempdb/WAL growth, autogrowth settings (avoid tiny increments), free disk space, bloat (PostgreSQL VACUUM/autovacuum tuning, `VACUUM FULL` takes exclusive locks), undo/version store retention.
- **PostgreSQL:** vacuum/autovacuum health, transaction ID wraparound prevention, replication slots (unused slots retain WAL and fill disks).
- **MySQL:** purge of binlogs, `innodb_file_per_table`, long-running transaction impact on undo.
- **Oracle:** tablespace and archive log management, AWR retention.
- **Log management:** truncate/rotate engine logs; retention of audit logs.
- **Patching and upgrades:** test against copies; compatibility levels and optimizer changes can alter plans (SQL Server compatibility level changes, PostgreSQL major version upgrades with `pg_upgrade`, MySQL 5.7->8.0 changes in defaults/collations); keep rollback path; verify application drivers.
- **Capacity planning:** growth trends for data, IOPS, connections, memory.
- **Data retention:** automate per policy (see `data-operations.md`).

## Monitoring and observability
Collect evidence to diagnose; do not guess.

| Area | What to watch |
|---|---|
| **Availability & health** | Instance/service up, replication state, failover events, disk free, error log severities, certificate expiry |
| **Query performance** | Slow queries (slow query log, `pg_stat_statements`, Query Store), top queries by CPU/IO/duration/executions, plan regressions, timeouts |
| **Connections** | Active/idle connections vs limit, connection pool usage in apps, connection storms, long idle-in-transaction sessions (PostgreSQL), login failures |
| **Locks and blocking** | Blocked sessions, longest blockers, lock wait time, escalation events |
| **Deadlocks** | Count and graphs (SQL Server `system_health` extended events, PostgreSQL log with `log_lock_waits`/`deadlock_timeout`, `SHOW ENGINE INNODB STATUS`, Oracle alert log/trace) |
| **Resources** | CPU, memory (buffer cache hit/page life expectancy as context only), IOPS and latency, throughput, tempdb/temp files, log write latency, network |
| **Storage growth** | Database/table/index sizes over time, log/WAL volume, backup size |
| **Replication** | Lag (seconds/bytes), replica health, conflicts, slot retention |
| **Errors and audit** | Error log entries, failed logins, permission changes, DDL events, sensitive-data access |
| **Application-side** | Query latency percentiles, error rates, retries, pool wait times, N+1 detections via tracing (OpenTelemetry, APM) |
Alerting: alert on actionable symptoms with thresholds and runbooks (backup missing, replication lag > RPO, disk > 80%, blocking > N minutes, deadlock spikes, error rate, connection saturation); avoid alert noise; use trends/baselines rather than only static thresholds.

Tools (examples, not required): SQL Server Query Store/DMVs/Extended Events/Management Studio reports; PostgreSQL `pg_stat_*`, `pg_stat_statements`, `auto_explain`, logs, `pgBadger`; MySQL Performance Schema/`sys` schema/slow log; Oracle AWR/ASH/OEM (licensed); cloud monitors (Azure Monitor/Query Performance Insight, CloudWatch/Performance Insights, Cloud Monitoring); Prometheus exporters + Grafana; APM tools.

## Incident response (production database issue)
1. **Prioritise safety:** stop further damage (pause the job/deployment, make read-only if needed); do not run destructive "quick fixes".
2. **Preserve evidence:** capture current state (running queries, blocking chains, error logs, plans, metrics) before restarting or killing sessions.
3. **Diagnose:** correlate with recent changes (deployments, migrations, statistics, traffic, failovers, storage).
4. **Choose the minimal safe mitigation** (kill a specific blocker, fail over, scale up, disable a feature, roll back an application change) and communicate impact.
5. **Recover data** if damaged: stop writes if needed, restore to a side copy/PITR, reconcile, with approval.
6. **Root cause and prevention:** write the postmortem; add monitoring, tests, constraints or runbooks.
Involve DBA/infrastructure for restores, failover, corruption and server-level changes.

## What to deliver as a developer
Clear requirements for RPO/RTO and retention; migration scripts with recovery notes; indexes and queries that avoid operational hazards (huge transactions, unbounded scans); health endpoints and meaningful query tagging/comments for traceability; documentation of jobs and dependencies.
