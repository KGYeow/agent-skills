# Data Types and Data Integrity

## Selecting data types
Principles: choose the smallest type that safely represents the domain's full range (including future growth); use exact types for exact values; use the type that expresses meaning (date for dates, not strings); match types between related columns (join keys, parameters, application types) to avoid implicit conversion; remember each provider's differences.

| Domain | Guidance | Provider notes |
|---|---|---|
| **Integers** | `smallint/int/bigint` sized to range; use `bigint` for high-volume surrogate keys that may exceed ~2.1 billion | SQL Server `tinyint` (0-255 unsigned), no unsigned types; MySQL has unsigned variants; PostgreSQL has none unsigned; Oracle uses `NUMBER(p,0)` |
| **Exact decimals / money** | `DECIMAL(p,s)`/`NUMERIC(p,s)` with explicit precision and scale; store currency amount plus currency code; or integer minor units. Never `FLOAT` for money | SQL Server `money` has rounding quirks in division; prefer `decimal`. Oracle `NUMBER(p,s)`; PostgreSQL `numeric` (arbitrary precision) |
| **Floating point** | `REAL/DOUBLE PRECISION/FLOAT` only for scientific/approximate data; never compare equality | SQL Server `float(n)`; Oracle `BINARY_FLOAT/DOUBLE` |
| **Character strings** | Variable-length by default; set realistic lengths; avoid `CHAR(n)` except truly fixed-width codes; unbounded text types for large free text | SQL Server `varchar(n/max)`; PostgreSQL `text`/`varchar(n)` (no performance difference; `text` is idiomatic); MySQL `varchar` byte limits by charset, `TEXT` types; Oracle `VARCHAR2` (empty string equals NULL), `CLOB` |
| **Unicode** | Use Unicode wherever user text may be multilingual | SQL Server `nvarchar` (UTF-16) or UTF-8 collations in 2019+ with `varchar`; PostgreSQL databases normally UTF-8; MySQL use `utf8mb4` (never legacy 3-byte `utf8`); Oracle `NVARCHAR2` or AL32UTF8 database charset; SQLite stores UTF-8/16 text |
| **Boolean** | Native `BOOLEAN` where available | PostgreSQL, MySQL (`TINYINT(1)` alias), SQLite (0/1); SQL Server `bit`; Oracle SQL has no boolean before 23ai (use `NUMBER(1)`/`CHAR(1)` + check) |
| **Date/time** | Separate date, time, timestamp with/without zone as needed; store instants in UTC; know precision and range | SQL Server: prefer `datetime2`, `date`, `time`, `datetimeoffset` over `datetime/smalldatetime` (legacy, 3.33 ms precision); PostgreSQL `timestamptz` (stores UTC; recommended for instants) vs `timestamp`; MySQL `DATETIME` vs `TIMESTAMP` (UTC conversion, 2038 limit on older versions); Oracle `DATE` includes time to the second, `TIMESTAMP [WITH TIME ZONE]`; SQLite has no date type (store ISO-8601 text, integer Unix time, or real) |
| **Binary / files** | `varbinary/bytea/BLOB`; store large files outside the database (object storage) with metadata and a reference, unless transactional coupling is required (SQL Server FILESTREAM/FileTable, PostgreSQL large objects) | Consider backup size and performance |
| **UUID/GUID** | Native `uuid` (PostgreSQL, MariaDB 10.7+), `uniqueidentifier` (SQL Server), `BINARY(16)` (MySQL/Oracle `RAW(16)`) over strings | Random UUID primary keys fragment clustered indexes (InnoDB, SQL Server); consider time-ordered UUIDs |
| **JSON** | Native types for variable payloads; validate and index paths | PostgreSQL `jsonb` (indexed, binary) vs `json`; MySQL `JSON`; SQL Server stores JSON in `nvarchar` (native JSON type only in the newest versions; verify); Oracle `JSON` (21c+) or `VARCHAR2/CLOB` + `IS JSON` |
| **Spatial** | Native geometry/geography | SQL Server `geometry/geography`, PostGIS, MySQL spatial, Oracle Spatial, SpatiaLite |
| **XML** | Native XML only for XML-centric data | SQL Server `xml`, PostgreSQL `xml`, Oracle `XMLType` |
| **Enumerations** | Lookup table or check constraint (or native enum where acceptable) | See objects reference |
| **Arrays** | PostgreSQL arrays are available; elsewhere use child tables | Normalise unless there is a deliberate reason |

### Conversion and comparison hazards
- Implicit conversions can silently alter results or disable index use (comparing `varchar` column to `nvarchar` parameter in SQL Server; numeric to string comparisons in MySQL; Oracle implicit date/char conversion depends on NLS settings).
- Use `CAST`/`CONVERT` explicitly; prefer `TRY_CAST`/`TRY_CONVERT` (SQL Server), safe parsing helpers elsewhere, for untrusted input.
- Collation and character set affect comparisons, uniqueness (case/accent-insensitive collations treat 'a' and 'A' as equal), sort order and join compatibility (collation conflict errors).
- Trailing spaces, `CHAR` padding and truncation behaviour differ; silent truncation may occur in lenient modes (MySQL non-strict `sql_mode`, SQL Server `SET ANSI_WARNINGS OFF`): enable strict modes.
- Time-zone handling: avoid server-local `NOW()` in business logic; set session/time-zone consistently.
- Precision: specify precision for timestamps; know rounding on conversion between types.
- Identity/sequence type overflow is an outage: size keys appropriately and monitor.

## Data integrity
Integrity types:
- **Entity integrity:** every row is uniquely identifiable (primary key, no NULL keys).
- **Referential integrity:** foreign keys reference existing parents.
- **Domain integrity:** values valid for the column (type, NOT NULL, CHECK, defaults).
- **User-defined / business integrity:** domain rules (balance not negative, end date after start date, one active record per owner).

### Constraints
| Constraint | Use | Notes |
|---|---|---|
| **PRIMARY KEY** | One per table; unique, not null | Choose stable, narrow keys |
| **FOREIGN KEY** | Relate tables; choose ON DELETE/UPDATE | Index the FK columns; avoid disabling; use deferred constraints (PostgreSQL/Oracle) for circular inserts |
| **UNIQUE** | Alternate keys, duplicate prevention | NULL handling differs by provider; use filtered/partial unique indexes for "unique among active rows" |
| **CHECK** | Domain rules on a row (ranges, allowed values, formats, cross-column rules like `end >= start`) | Must be deterministic; no subqueries in most providers; MySQL enforces CHECK from 8.0.16 / MariaDB 10.2.1 (older versions parse but ignore); SQLite enforces |
| **NOT NULL** | Default for columns that must have a value | Nullability communicates meaning; avoid sentinel values ('N/A', 1900-01-01, -1) |
| **DEFAULT** | Sensible defaults (creation timestamps, status) | Defaults are not validation |
| **EXCLUSION** (PostgreSQL) | Prevent overlapping ranges | Provider-specific |
| **Deferrable constraints** | Check at commit | PostgreSQL, Oracle |
| **Assertions** | Cross-table declarative rules | Standard SQL but essentially unsupported; use triggers/transactions/design |
Name constraints explicitly. Validate existing data before adding a constraint to a populated table (`WITH CHECK` in SQL Server so the constraint is trusted by the optimiser; `NOT VALID` then `VALIDATE CONSTRAINT` in PostgreSQL to limit locking).

### Where to enforce rules
| Layer | Role |
|---|---|
| **Database** | Last line of defence; guarantees integrity regardless of client, tool, script or bug. Enforce: keys, uniqueness, not null, referential integrity, domain checks, critical invariants |
| **Application** | User-friendly validation and messages, complex cross-entity workflows, rules needing external data. Pre-validates to avoid round-trips |
| **Business-rule layer** | Policy that can change frequently or is conditional; may be partly in the database if consistency across clients is essential |
Rule of thumb: if violating it would corrupt data or be unrecoverable, enforce it in the database; also validate in the application for good UX. Translate database constraint violations into friendly messages in the application.

### Preventing duplicates and inconsistencies
- Unique constraints on natural/business keys; unique indexes with expression normalisation (`lower(email)`; computed columns) for case-insensitive uniqueness.
- Idempotency keys for retried operations.
- Avoid check-then-insert races: rely on the constraint plus handle the violation, or use upsert / appropriate locking.
- Avoid storing derived values; if necessary, maintain via generated/computed columns or triggers and verify.
- Periodic integrity checks (orphan queries, duplicate queries, `DBCC CHECKCONSTRAINTS`, reconciliation reports).
- Do not disable constraints/triggers during loads without re-enabling, re-validating and getting approval.

## Data validation at boundaries
Validate ingestion (imports, APIs, ETL) into staging, with rejection tables and error reporting; then transform and load into constrained tables. Never rely on the importer to enforce what the schema can enforce.
