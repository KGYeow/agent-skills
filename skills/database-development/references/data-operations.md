# Data Operations and Data Management

Any change to existing data is higher risk than a schema change: it may be irreversible and
silently wrong. Treat it as a controlled operation.

## Safety protocol for modifying existing data
1. **Define the intent and the exact set** of rows affected, in words and as a `SELECT`.
2. **Confirm environment** (server/database) before running anything. Do not run against production without explicit approval.
3. **Preview:** run the equivalent `SELECT` and record the row count and a sample; compare with expectation.
4. **Protect:** verified backup or snapshot, or copy affected rows to a backup/audit table (`SELECT ... INTO`/`CREATE TABLE AS`) with a timestamp and reason; know the restore path.
5. **Execute in a transaction** (where practical) with a `WHERE` that matches the previewed set; check rows affected equals expected before committing; use `ROLLBACK` for rehearsals.
6. **Validate** after: counts, spot checks, integrity checks, dependent totals.
7. **Record:** script in source control or ticket, who/when/why, before/after counts.
8. **Be careful with** triggers (side effects), cascades, replication, audit columns (`updated_at` semantics), and application caches.
For large changes, rehearse on a restored copy with representative data and timing.

## Import and export
- **Staging pattern:** load raw data into a staging table (all text or loose types, no constraints) -> validate/clean -> transform -> load into target tables; log rejects with reasons. Keeps bad data from poisoning production tables and gives re-runnability.
- **Bulk loading tools:** SQL Server `BULK INSERT`, `bcp`, `OPENROWSET(BULK)`, `SqlBulkCopy`, SSIS; PostgreSQL `COPY` / `\copy`; MySQL `LOAD DATA [LOCAL] INFILE` (disabled by default for security reasons in many setups), `mysqlimport`; Oracle SQL*Loader, external tables, Data Pump; SQLite `.import`. Prefer these over row-by-row `INSERT` for volume.
- Define file format contract: encoding (UTF-8), delimiter/quote/escape rules, header, null representation, date/number formats, time zone, line endings. Validate row counts and checksums on both sides.
- Do not construct import SQL by concatenating file content (injection); use parameters or bulk APIs.
- **Export:** select explicit columns, stable ordering, consistent formats; mask sensitive columns; consider size and streaming; for large exports use provider tools; protect exported files (encryption, access, retention).
- Idempotent loads: use natural/business keys or batch ids to avoid duplicates on rerun; record load batches (batch id, source file, row counts, status).
- Minimal logging/bulk-logged modes speed loads but change recoverability (SQL Server recovery model implications); coordinate with the DBA. Consider disabling non-critical indexes during huge loads only with a documented rebuild step; do not disable constraints without re-validation.

## Bulk update, delete and batching
- Large single statements can: fill the transaction log, hold locks for long periods, escalate locks, block users, delay replication, and take very long to roll back.
- **Batch** (e.g. 1,000-50,000 rows per batch depending on row size, indexes and platform; tune by measurement): loop with a key range or `TOP (n)`/`LIMIT n` and a predicate that excludes processed rows, commit per batch, short pause if needed, log progress, make restartable.
  - Prefer **keyset-driven batches** (`WHERE id > @last AND id <= @last + @size`) for stable progress over repeatedly scanning.
  - Delete in batches ordered by an indexed key; for removing most of a table, consider creating a new table with the rows to keep, swapping, and dropping the old (or `TRUNCATE`/partition switch/drop partition where suitable).
  - Partition switching/dropping (SQL Server `SWITCH`, PostgreSQL `DETACH/DROP PARTITION`, Oracle `DROP PARTITION`) is the fastest retention mechanism for time-based data.
- Understand transactional implications: one big transaction = atomic but heavy; batches = lighter but partially applied on failure, so design for idempotent resumption and define the acceptable intermediate state.
- Monitor log/WAL growth, replication lag, lock waits, and tempdb; throttle if necessary.
- Disable/enable triggers or constraints only with approval and documented re-enable/validate steps.

## Upsert and synchronisation
- Use provider upsert syntax with a unique key (see `sql-development.md`); handle concurrency and duplicates in the source (a source with duplicate keys makes `MERGE` fail or choose arbitrarily: de-duplicate first).
- Synchronisation patterns: full refresh (small data), incremental by watermark (`updated_at` > last run; beware ties and clock skew, use a high-water mark with overlap and idempotent upserts), change tracking/CDC/logical replication/temporal history for exact change sets, tombstones for deletes, and checksums/hash comparison to detect changes.
- Two-way sync needs conflict rules (last-writer-wins, source-of-truth per field).
- Handle deletes explicitly (hard delete propagation, soft delete flags).
- Prefer replication/CDC features or integration tools for ongoing sync rather than bespoke triggers when scale or reliability demands.

## Data transformation and cleansing
- Profile first: null rates, distinct counts, min/max, patterns, outliers, referential gaps, duplicates.
- Transformations are explicit, ordered, documented, and reversible where feasible (keep original values in staging or source columns).
- Typical fixes: trim/normalise case and whitespace, standardise codes via mapping tables, parse dates with explicit formats, split/merge fields, handle encodings, convert units, resolve default values (distinguish unknown vs not applicable vs empty).
- Do not guess; flag uncertain records for review rather than silently "fixing".

## Duplicate detection and resolution
- Define duplicate criteria (exact key match, normalised match, fuzzy match with thresholds); decide the surviving record rule (most recent, most complete, trusted source).
- Detect: `GROUP BY keys HAVING COUNT(*) > 1`; windows `ROW_NUMBER() OVER (PARTITION BY normalised_keys ORDER BY survivor_rule)`; fuzzy matching via provider features (`pg_trgm`, `SOUNDEX`, `DIFFERENCE`, Levenshtein functions) or dedicated tools.
- Resolve: re-point child references to the survivor **before** deleting duplicates; keep a merge log (old id -> new id); then add the unique constraint to prevent recurrence.

## Reconciliation and validation
- Compare source and target: row counts, sums of key measures, min/max, distinct counts, hash/checksum aggregates per partition/day, `EXCEPT`/anti-joins for missing/extra rows, sample-level field comparison.
- Explain differences (rejects, filters, timing) rather than accepting approximate matches.
- Keep reconciliation queries as repeatable scripts; run after each load; alert on variance thresholds.
- Referential and domain checks: orphan queries, out-of-range values, nulls in required fields, duplicate natural keys.
- Financial/regulated data: enforce balanced controls and sign-off.

## Batch processing and large datasets
- Process in sets; avoid row-by-row cursors/loops unless required; use window functions and joins.
- Chunk by key/date; parallelise across disjoint partitions with care for locks; bound memory.
- Make jobs idempotent and restartable with checkpoint/status tables; record start/end/row counts/errors; handle poison records without halting everything.
- Prefer streaming (server-side cursors, `fetch` sizes, `SqlDataReader`, async iterators) over loading entire result sets into application memory.
- Schedule heavy jobs off-peak; consider resource governance to protect OLTP.
- Use temporary/staging tables with indexes for complex multi-step transformations; clean up.

## Archival, retention and purging
- Define retention per data class from legal/business requirements (not assumptions); document and get sign-off.
- **Archive** (move older/cold data to cheaper storage/tables/partitions/another database/data lake) when it must remain retrievable; **purge** (delete) when it must not be retained, including from backups per policy; **anonymise** where aggregates must persist but identities must go.
- Mechanisms: partitioning with sliding window, scheduled batched deletes, archive tables with the same schema (plus `archived_at`), temporal table history retention policies (SQL Server `HISTORY_RETENTION_PERIOD`), TTL features in NoSQL stores.
- Preserve referential integrity: archive parent-child sets together; keep tombstones/IDs where other systems reference them.
- Verify archives are restorable and queryable; record what was archived and when; protect archived sensitive data equally.
- Purging is destructive: dry-run counts, backups, approval, audit log.

## Auditability and recovery
- Record who changed what, when and why for corrective data operations (ticket reference, script hash).
- Keep before-images for bulk corrections until the change is accepted and the retention period passes.
- Know the recovery plan: restore backup, point-in-time recovery (PITR), flashback (Oracle), temporal table history, or reapply from source.

## Review checklist
Exact scope previewed? Counts match? Backup/before-image exists? Transaction or batch strategy fits size? Locks/log impact assessed? Idempotent and restartable? Triggers/cascades considered? Validation queries ready? Audit trail recorded? Approval for production obtained?
