# Transactions and Concurrency Control

## ACID
- **Atomicity:** all or nothing. **Consistency:** moves from one valid state to another (constraints hold). **Isolation:** concurrent transactions do not see each other's partial work (to a configurable degree). **Durability:** committed work survives crashes (write-ahead logging; synchronous commit settings affect this).

## Transaction boundaries
- A transaction wraps statements that must succeed or fail together (transfer between accounts, order + lines + inventory movement).
- Keep transactions **short**: do validation and non-database work (HTTP calls, user interaction, file I/O) outside; never hold a transaction open across user think-time.
- Begin late, commit early; access objects in a consistent order across code paths to reduce deadlocks.
- Autocommit/implicit transactions: each statement commits independently by default; multi-statement atomicity requires an explicit transaction.
- DDL transactionality differs: PostgreSQL and SQL Server DDL is largely transactional; MySQL/MariaDB and Oracle DDL implicitly commit; SQLite DDL is transactional.
- **Savepoints** allow partial rollback (`SAVEPOINT`, `ROLLBACK TO`; SQL Server `SAVE TRANSACTION`). Nested transactions in SQL Server are counters, not independent: an inner `ROLLBACK` rolls back everything.
- Error handling: roll back on error and rethrow. SQL Server: `SET XACT_ABORT ON` plus `TRY...CATCH` (check `XACT_STATE()`); PostgreSQL: a failed statement aborts the whole transaction until rollback/savepoint; MySQL InnoDB rolls back only the failing statement (unless deadlock/timeouts roll back whole transaction depending on settings); Oracle statement-level rollback within a transaction.
- Do not use distributed transactions (two-phase commit, MSDTC, XA) unless necessary; prefer sagas/outbox/idempotent processing.
- Application-level transaction scope: unit of work / `TransactionScope` / ORM `SaveChanges` boundaries; be explicit about what is atomic. Avoid accidental promotion to distributed transactions (multiple connections in one scope).

## Isolation levels and read phenomena
| Phenomenon | Description |
|---|---|
| **Dirty read** | Read uncommitted changes of another transaction |
| **Non-repeatable read** | Re-reading a row returns different data after another commit |
| **Phantom read** | Re-running a range query returns different rows |
| **Lost update** | Two transactions read then write; one overwrites the other |
| **Write skew** | Two transactions read overlapping data and update different rows, violating an invariant (needs serializable or explicit locking) |

SQL standard levels: READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE (higher = fewer anomalies, more blocking/aborts). Implementations differ greatly:

| Provider | Default | Notes |
|---|---|---|
| **SQL Server** | READ COMMITTED (locking, shared locks block writers/writers block readers). Azure SQL Database defaults to READ COMMITTED SNAPSHOT (RCSI) | Enable RCSI (row versioning, readers don't block writers; uses tempdb version store) for most OLTP; SNAPSHOT isolation (transaction-level, update conflicts error 3960); SERIALIZABLE uses range locks; `NOLOCK`/READ UNCOMMITTED permits dirty/duplicate/missing reads: avoid for correctness-sensitive data |
| **PostgreSQL** | READ COMMITTED (MVCC; each statement sees a fresh snapshot) | REPEATABLE READ is snapshot isolation (prevents phantoms; can raise serialization failures); SERIALIZABLE uses SSI and may abort with `40001` (retry); READ UNCOMMITTED behaves as READ COMMITTED |
| **MySQL / MariaDB (InnoDB)** | REPEATABLE READ (MVCC consistent reads; next-key/gap locks for locking reads and writes) | Gap locks can cause unexpected blocking/deadlocks; READ COMMITTED reduces gap locking; `SELECT ... FOR UPDATE`/`FOR SHARE` read latest committed data |
| **Oracle** | READ COMMITTED (statement-level read consistency via undo) | SERIALIZABLE is snapshot-like (ORA-08177 on conflict); READ ONLY transaction option; readers never block writers |
| **SQLite** | SERIALIZABLE-like (single writer); WAL mode allows readers concurrent with one writer | Use `BEGIN IMMEDIATE` for write transactions to avoid upgrade deadlocks; set busy timeout |

Choose the lowest level that preserves required invariants, then handle conflicts (retry). Do not raise isolation globally to fix one race; target the critical section.

## Locking and blocking
- Lock types: shared (read), exclusive (write), update/intent locks, row/page/table granularity; key-range locks under serializable. SQL Server may escalate row/page locks to table locks (default threshold about 5,000 locks); PostgreSQL has row-level locks stored in tuples plus table-level lock modes (DDL takes strong locks; `ALTER TABLE` can block behind long transactions and block everyone behind it); InnoDB uses row, gap and next-key locks; Oracle has row locks and no escalation.
- **Blocking** (one session waits for another's lock) is normal but harmful if long. Causes: long transactions, missing indexes (scans lock many rows), poor access order, user interaction inside transactions, DDL on busy tables.
- **Deadlock:** cyclic waits; the engine kills a victim (SQL Server error 1205, PostgreSQL `40P01`, MySQL 1213, Oracle ORA-00060). Mitigations: consistent access order, short transactions, proper indexes, lower isolation/RCSI/MVCC, retries, `SELECT ... FOR UPDATE` early to take locks in order, smaller batch sizes.
- Explicit locking: `SELECT ... FOR UPDATE [NOWAIT | SKIP LOCKED]` (PostgreSQL, MySQL 8, Oracle), `UPDLOCK`/`ROWLOCK`/`READPAST` hints (SQL Server), `sp_getapplock`/advisory locks (PostgreSQL `pg_advisory_lock`, MySQL `GET_LOCK`, Oracle `DBMS_LOCK`) for application-level mutexes. `SKIP LOCKED`/`READPAST` suits work queues.
- Lock timeouts: configure (`SET LOCK_TIMEOUT`, `lock_timeout`, `innodb_lock_wait_timeout`) so failures are bounded.

## Concurrency control strategies
- **Pessimistic:** lock rows when reading with intent to update. Safe, more blocking; use for high contention, short critical sections, queues, inventory/counters.
- **Optimistic:** read freely, detect conflicts at write using a version token (`rowversion`/`timestamp` in SQL Server, `xmin` in PostgreSQL, a `version` integer column, `updated_at` with equality check): `UPDATE ... SET ..., version = version + 1 WHERE id = @id AND version = @version`; zero rows affected means conflict -> reload/merge/inform the user. Ideal for low contention and user-edit scenarios (ORM concurrency tokens).
- **Atomic updates:** `UPDATE t SET qty = qty - 1 WHERE id = @id AND qty > 0` avoids read-modify-write races without explicit locks; check rows affected.
- **MVCC** (PostgreSQL, Oracle, MySQL InnoDB, SQL Server RCSI/SNAPSHOT) gives readers consistent snapshots without blocking writers at the cost of version storage and cleanup (VACUUM, undo, version store) and long-transaction bloat.
- **Unique constraints and upsert** serialise duplicate creation safely.
- **Idempotency:** unique request keys so retries do not duplicate work.
- **Queues in tables:** claim rows with `SKIP LOCKED`/`READPAST` and an atomic status update; avoid polling hot loops.
- **Sequence numbers without gaps:** require a serialised counter; avoid unless legally required.

## Retries
- Retry transient failures (deadlock victim, serialization failure, connection drop, lock timeout) with bounded attempts, exponential backoff and jitter, on the **whole transaction**, never on a half-completed one; make the operation idempotent.
- Do not retry non-transient errors (constraint violations, syntax, permission).
- Cloud databases add transient errors (failover, throttling); use the platform's retry policy (e.g. connection resiliency in drivers/ORMs).

## Evaluating transaction risks (review prompts)
Partial updates (multi-step without a transaction)? Race between check and act? Lost updates? Invariant across rows (write skew)? Deadlock potential from lock ordering? Transaction held open during external calls or user input? Long batch inside one transaction (log growth, lock escalation)? Reads that must be repeatable? Behaviour under retry? Differences if the provider's default isolation changes?

## Testing concurrency
Reproduce with two sessions/scripts interleaving statements, parallel test harnesses, or load tools; assert invariants (no negative stock, no duplicates, totals match); test deadlock retry paths; include in integration tests against the real provider (behaviour differs from in-memory fakes).
