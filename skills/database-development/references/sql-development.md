# SQL Development and Query Engineering

Standard SQL is a baseline; every provider deviates. State the target provider/version. When
writing portable SQL, restrict to widely supported constructs and say so. Examples below are
labelled when provider-specific.

## Principles
1. Prefer clear, readable SQL; one idea per CTE/subquery step; consistent formatting (keywords uppercase or lowercase consistently, one clause per line, aliases meaningful, indentation).
2. Qualify all columns with aliases in multi-table queries.
3. List explicit columns in production code and views (avoid `SELECT *`): stable contracts, less I/O, enables covering indexes. (`SELECT *` is fine for exploration and inside `EXISTS`.)
4. Understand NULL (three-valued logic).
5. Prevent accidental row multiplication (many-to-many joins, joining before aggregating).
6. Match data types in comparisons and joins to avoid implicit conversion (which can disable index use).
7. Avoid repeated calculation; compute once (CTE, `CROSS APPLY`/`LATERAL`, derived table) where it helps readability or plan.
8. Logical equivalence does not mean equal cost. Verify plans on the target provider; do not assume a rewrite is faster.
9. Make results deterministic: `ORDER BY` with a unique tiebreaker whenever order or pagination matters; without `ORDER BY` there is no guaranteed order.
10. Parameterise all inputs (see `security.md`).
11. Comment the why of non-obvious logic; do not comment the obvious.

## Logical processing order (conceptual)
FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> window functions -> SELECT (aliases defined) -> DISTINCT -> ORDER BY -> OFFSET/FETCH/LIMIT/TOP. Consequences: aliases from SELECT usually cannot be used in WHERE/GROUP BY (provider exceptions exist, e.g. MySQL/PostgreSQL allow some alias use in GROUP BY/ORDER BY); window functions cannot appear in WHERE (wrap in a CTE/subquery); filter rows in WHERE before aggregation and use HAVING only for aggregate conditions.

## Core statements
- **SELECT:** project needed columns, filter early, join on keys. 
- **INSERT:** always list target columns (`INSERT INTO t (a,b) VALUES (...)`); multi-row `VALUES` and `INSERT ... SELECT` for sets; capture generated keys with provider mechanisms (`OUTPUT` / `RETURNING` / `LAST_INSERT_ID()` / `SCOPE_IDENTITY()`; avoid `@@IDENTITY` in SQL Server).
- **UPDATE:** always have a verified `WHERE`; preview with a `SELECT` using the same predicate; join-update syntax differs by provider (`UPDATE ... FROM` in SQL Server/PostgreSQL, multi-table `UPDATE` in MySQL, correlated subquery or `MERGE` in Oracle).
- **DELETE:** same discipline; consider soft delete/archival; mind FK cascades and triggers; for large deletes batch (see `data-operations.md`). `TRUNCATE` is minimally logged/DDL-like, resets identity in some providers, may be blocked by FKs, and may be non-transactional in some (MySQL implicit commit).
- **Upsert / MERGE:**
  - Standard `MERGE` exists in SQL Server, Oracle, PostgreSQL 15+. SQL Server `MERGE` has a history of bugs and concurrency pitfalls; use `HOLDLOCK`/careful testing or separate update/insert statements.
  - PostgreSQL: `INSERT ... ON CONFLICT (cols) DO UPDATE/NOTHING`.
  - MySQL/MariaDB: `INSERT ... ON DUPLICATE KEY UPDATE`; `REPLACE` deletes then inserts (avoid unless intended).
  - SQLite: `INSERT ... ON CONFLICT DO UPDATE` (3.24+).
  - Upserts need a unique constraint/index on the match key; handle concurrency.
- **Returning affected data:** `OUTPUT` (SQL Server), `RETURNING` (PostgreSQL, SQLite 3.35+, MariaDB for INSERT/DELETE, Oracle `RETURNING INTO`).

## Joins
| Join | Returns | Use |
|---|---|---|
| INNER | matching rows only | required relationships |
| LEFT (OUTER) | all left rows + matches or NULLs | optional relationships; "find without" with `IS NULL` on right key |
| RIGHT | mirror of LEFT | rarely; rewrite as LEFT for readability |
| FULL OUTER | all rows from both | reconciliation/diff; not supported in SQLite (older) or MySQL natively (emulate with UNION) |
| CROSS | Cartesian product | deliberate combinations (calendar x entities); never accidental |
| Self-join | table with itself | hierarchies, comparing rows, prefer window functions for adjacent-row logic |
| LATERAL / CROSS APPLY / OUTER APPLY | per-row subquery | top-N per group, calling table functions. `CROSS/OUTER APPLY` (SQL Server, Oracle 12c+), `LATERAL` (PostgreSQL, MySQL 8.0.14+) |

Pitfalls:
- **Filter on the outer table in WHERE turns a LEFT JOIN into an INNER JOIN.** Put right-table predicates in the ON clause to preserve left rows.
- **Fan-out:** joining one-to-many then aggregating parent measures duplicates them. Aggregate child rows first, then join, or use `EXISTS`.
- Join conditions on non-unique columns multiply rows; verify cardinality.
- `NOT IN (subquery)` returns nothing if the subquery yields any NULL; prefer `NOT EXISTS`.

## Subqueries, CTEs and set operations
- **Scalar subquery** must return at most one row; **correlated subquery** references the outer row (can be slow if executed per row; the optimiser often unnests; verify).
- **`EXISTS` / `NOT EXISTS`:** semi/anti-joins; short-circuit; NULL-safe; prefer for existence checks over `COUNT(*) > 0` and `IN` with nullable subqueries.
- **CTE (`WITH`):** readability and recursion. Not necessarily materialised: PostgreSQL 12+ inlines non-recursive, side-effect-free CTEs used once (`MATERIALIZED`/`NOT MATERIALIZED` hints), older PostgreSQL always materialised; SQL Server inlines CTEs (no guaranteed caching; referencing twice executes twice); MySQL 8 may merge or materialise; Oracle may inline or materialise. Do not use a CTE assuming it is computed once.
- **Recursive CTE:** anchor + recursive member with `UNION ALL`; add a termination guarantee (depth counter, cycle detection) and set limits (`OPTION (MAXRECURSION n)` in SQL Server, default 100; PostgreSQL `CYCLE` clause in 14+; MySQL `cte_max_recursion_depth`). Syntax: `WITH RECURSIVE` (PostgreSQL, MySQL, SQLite, MariaDB), `WITH` only (SQL Server, Oracle).
- **Set operations:** `UNION ALL` (no de-duplication, cheaper) vs `UNION` (distinct, sort/hash cost); `INTERSECT`; `EXCEPT` (`MINUS` in Oracle). Column counts/types must align.
- **Derived tables and temp structures:** temporary tables (indexed, statistics, reusable within a session; `#t` in SQL Server, `CREATE TEMP TABLE` in PostgreSQL/MySQL/SQLite, global temporary tables in Oracle) are good for staged intermediate results; table variables (SQL Server) have limited statistics (improved from 2019 with deferred compilation) and suit small sets; PostgreSQL/Oracle/MySQL have no equivalent of table variables.

## Aggregation and window functions
- Aggregates: `COUNT(*)` counts rows, `COUNT(col)` ignores NULLs, `COUNT(DISTINCT col)`; `SUM/AVG/MIN/MAX` ignore NULLs (`AVG` over an all-NULL set returns NULL; integer averages in some providers truncate: cast to decimal).
- `GROUP BY` all non-aggregated selected columns (MySQL with `ONLY_FULL_GROUP_BY` disabled and SQLite allow ambiguous columns; avoid).
- `GROUPING SETS`, `ROLLUP`, `CUBE` for subtotals (MySQL supports `WITH ROLLUP` only).
- Conditional aggregation: `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` (or `FILTER (WHERE ...)` in PostgreSQL/SQLite).
- String aggregation: `STRING_AGG` (SQL Server 2017+, PostgreSQL 9.0+), `GROUP_CONCAT` (MySQL/MariaDB/SQLite; length limit `group_concat_max_len`), `LISTAGG` (Oracle; length overflow handling).
- **Window functions** (SQL:2003; supported broadly: SQL Server 2005+, PostgreSQL 8.4+, MySQL 8.0+, MariaDB 10.2+, Oracle 8i+, SQLite 3.25+):
  - Ranking: `ROW_NUMBER()` (unique), `RANK()` (gaps), `DENSE_RANK()`, `NTILE(n)`.
  - Offset: `LAG`/`LEAD`, `FIRST_VALUE`/`LAST_VALUE` (mind default frame), `NTH_VALUE`.
  - Aggregates over windows: running totals, moving averages with `ROWS BETWEEN ...` (prefer `ROWS` over default `RANGE` for performance and predictability).
  - `PARTITION BY` restarts per group; `ORDER BY` in the window defines sequence; add tiebreakers.
  - Top-N per group: `ROW_NUMBER() OVER (PARTITION BY g ORDER BY ...)` in a CTE, then filter `rn = 1`.
  - Deduplication: same pattern, delete where `rn > 1` (provider-specific delete-through-CTE syntax).

## NULL handling
- `NULL = NULL` is unknown, not true. Use `IS NULL` / `IS NOT NULL`; `IS [NOT] DISTINCT FROM` (PostgreSQL, SQL Server 2022+, SQLite, MariaDB `<=>`, MySQL `<=>`) for null-safe comparison.
- `WHERE x <> 5` excludes NULL rows; handle explicitly if needed.
- `COALESCE` (standard, multiple args) over provider-specific `ISNULL`/`NVL`/`IFNULL` (note type precedence quirks: SQL Server `ISNULL` takes first argument's type).
- Aggregates ignore NULLs; `NULL + 1` is NULL; concatenation with NULL yields NULL in standard SQL (SQL Server with `CONCAT` treats as empty; Oracle treats empty string as NULL).
- `NULLIF(a,b)` to avoid division by zero: `x / NULLIF(y,0)`.
- Sorting NULLs: placement differs (`NULLS FIRST/LAST` supported by PostgreSQL, Oracle, SQLite 3.30+; SQL Server and MySQL sort NULLs first ascending).
- `UNIQUE` constraints and NULLs: PostgreSQL/MySQL/Oracle allow multiple NULLs; SQL Server allows one NULL in a unique index/constraint (use filtered index for multiple). PostgreSQL 15 offers `NULLS NOT DISTINCT`.

## Conditional logic
`CASE WHEN ... THEN ... ELSE ... END` (searched or simple); always include `ELSE` or accept NULL deliberately; branches must return compatible types; avoid `CASE` in predicates that block index use when a rewrite is possible.

## Dates and times
- Store instants in UTC with a time-zone-aware or well-documented type; store local time plus zone only when business meaning needs it (appointments).
- Use half-open ranges for time filters: `ts >= @start AND ts < @next_day` rather than `BETWEEN` with end-of-day hacks, and keep the column bare in the predicate (sargable) instead of `CAST(ts AS date) = ...` or `YEAR(ts) = ...` (use ranges or computed/functional indexes).
- Date arithmetic is provider-specific: `DATEADD/DATEDIFF` (SQL Server), `+ INTERVAL '1 day'`/`age()` (PostgreSQL), `DATE_ADD/DATEDIFF/TIMESTAMPDIFF` (MySQL), date arithmetic and `ADD_MONTHS` (Oracle), `date(..., '+1 day')` (SQLite). `DATEDIFF` in SQL Server counts boundary crossings, not elapsed time.
- Beware daylight saving, leap years, month-end arithmetic, week definitions (first day of week, ISO weeks), and server time zone settings. Use `CURRENT_TIMESTAMP`/provider UTC functions deliberately.
- Avoid implicit string-to-date conversion; use ISO 8601 literals or typed parameters.

## Strings, numbers, JSON
- Strings: collation determines case/accent sensitivity and sorting; use parameters not concatenation; `LIKE 'abc%'` can use an index, `LIKE '%abc'` generally cannot (use full-text, trigram `pg_trgm`, or reverse indexes); escape wildcards; trimming and padding semantics (`CHAR` padding); length functions differ (`LEN` ignores trailing spaces in SQL Server; `LENGTH`, `CHAR_LENGTH`).
- Numbers: integer division semantics differ (`/` truncates in SQL Server/PostgreSQL for integers; MySQL returns decimal); use exact `DECIMAL/NUMERIC` for money; avoid float equality; rounding modes differ (banker's vs half-up); overflow behaviour (error vs wrap) differs.
- JSON: SQL Server `JSON_VALUE/JSON_QUERY/OPENJSON/FOR JSON` (2016+); PostgreSQL `->`, `->>`, `@>`, `jsonb_*`, `jsonb_path_query`; MySQL `->`, `->>`, `JSON_EXTRACT`, `JSON_TABLE`; Oracle `JSON_VALUE`, `JSON_TABLE`; SQLite JSON1. SQL/JSON standard functions are partially implemented; verify.

## Pagination
| Method | Syntax | Notes |
|---|---|---|
| Offset | `OFFSET n ROWS FETCH NEXT m ROWS ONLY` (SQL Server 2012+ requires `ORDER BY`; PostgreSQL, Oracle 12c+, standard); `LIMIT m OFFSET n` (PostgreSQL, MySQL, MariaDB, SQLite); `TOP (m)` (SQL Server, no offset); `ROWNUM` (older Oracle) | Cost grows with offset; unstable if data changes |
| Keyset / seek | `WHERE (sort_key, id) > (@last_key, @last_id) ORDER BY sort_key, id LIMIT m` (row-value comparison where supported, otherwise expanded boolean logic) | Stable and fast with a matching index; no random page jumps |
Always include a unique tiebreaker in `ORDER BY`. Count queries for total pages can be as expensive as the page; consider approximate counts or omit.

## Dynamic SQL
Use only when structure (table/column names, variable predicates) cannot be static. Parameterise values (`sp_executesql` with parameters, `EXECUTE ... USING`, `PREPARE/EXECUTE`, `DBMS_SQL`/bind variables); validate/whitelist identifiers and quote them with the provider's safe quoting function (`QUOTENAME`, `format('%I')`, `DBMS_ASSERT`). Never concatenate user input. Dynamic SQL bypasses compile-time checks and ownership chaining differences; test permissions.

## Readability patterns
```sql
-- Provider-neutral style example: aggregate children first to avoid row multiplication
WITH order_totals AS (
    SELECT ol.order_id, SUM(ol.quantity * ol.unit_price) AS total_amount
    FROM order_line AS ol
    GROUP BY ol.order_id
)
SELECT o.order_id, o.customer_id, ot.total_amount
FROM customer_order AS o
INNER JOIN order_totals AS ot ON ot.order_id = o.order_id
WHERE o.order_date >= :start_date AND o.order_date < :end_date
ORDER BY o.order_date, o.order_id;
```
(Parameter marker syntax varies: `@name`, `:name`, `$1`, `?`.)

## Review checklist
Right join types; no unintended fan-out; NULL behaviour intended; sargable predicates; explicit columns; deterministic ordering; parameterised; set-based rather than row-by-row (avoid cursors/loops unless justified); no implicit conversions; correct transaction/locking implications; compatible with target provider/version; tested with empty, NULL, duplicate and boundary data.
