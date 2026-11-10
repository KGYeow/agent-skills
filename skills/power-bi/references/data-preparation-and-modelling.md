# Data Preparation (Power Query) and Semantic Modelling

## Part A. Power Query and M

### A1. Where should a transformation happen?

Guideline: do the work as far upstream as practical, and as far downstream as necessary.

| Layer | Best for | Avoid |
|---|---|---|
| Source system / view / warehouse | Joins across large tables, heavy aggregation, business rules shared by many consumers, data-quality fixes | Putting report-only logic in shared source objects |
| Power Query | Shaping for the model: renaming, typing, filtering rows, removing columns, simple merges/appends, unpivoting, light cleansing; preferably foldable | Heavy row-by-row logic, cross-source joins on big data, work that breaks query folding unnecessarily |
| Semantic model (relationships, calculated columns) | Relationships, sort orders, hierarchies, small derived attributes needed for slicing | Large calculated columns that could be computed upstream |
| DAX measures | Aggregations and calculations that respond to filters | Row-level reshaping or text cleaning |
| Visual / report level | Formatting and presentation | Business logic |

Decision shortcuts:
- Needed by several reports -> source, a dataflow, or a shared semantic model.
- Depends on user filter selection -> DAX measure.
- Used to slice/group/sort rows -> column (prefer computing it upstream).
- A one-off cleanup of messy source text -> Power Query.

### A2. Source connections and parameters

- Use parameters for server, database, file paths, and environment-specific values so the
  same file moves across development, test, and production.
- Do not hardcode credentials or secrets in M code. Credentials are set in the Service or
  data source settings, not in the query.
- Prefer a stable, documented source object (view or table) over an ad hoc native SQL
  statement. A native query can limit folding of later steps (verify per connector).
- Choose gateway-compatible sources and set privacy levels deliberately (see the Formula
  Firewall note in A6).

### A3. Query organisation

- Organise queries in layers (configuration, functions, staging, transformations, model
  tables, support) and group them proportionally to project size. Group placement, naming
  prefixes, load decisions, and dependency rules are defined in `power-query-organisation.md`.
- Read each source object once and reference it downstream; do not duplicate queries.
- Delete unused queries and steps. Name steps by effect (see `naming-conventions.md`).

### A4. Data types

- Set data types explicitly as the last step of shaping, and only for columns you keep.
- Use the narrowest suitable type: Whole Number for counts/keys, Fixed Decimal Number
  (Currency) for money, Date instead of Date/Time when time is not needed, Text for codes
  with leading zeros.
- Do not rely on automatic type detection for stable pipelines.
- Split Date/Time columns into Date and Time columns when both are needed; this reduces
  cardinality and memory.

### A5. Cleansing and transformation practices

- Remove columns early (keep only what the model and report need). Prefer `Table.SelectColumns`
  (keep list) over `Table.RemoveColumns` when the source schema may change, so new
  source columns do not silently load.
- Filter rows as early as possible, especially on indexed/partitioned columns, so the
  filter folds to the source.
- Trim and clean text with `Text.Trim` and `Text.Clean`; standardise case where grouping
  depends on it.
- Replace placeholder values (`"N/A"`, `-`, empty strings) with `null` deliberately.
- Avoid unnecessary steps: repeated type changes, duplicate sorting, redundant column
  reordering.
- Avoid `Table.Buffer`, `List.Buffer`, and row-by-row custom functions unless there is a
  proven need; they often break folding and increase memory use.
- Avoid unnecessary index columns, which break query folding for subsequent steps.

### A6. Query folding

Query folding means Power Query translates steps into a native query that the source
executes, so less data is moved and refresh is faster.

- Check folding: right-click a step and look for View Native Query (enabled means the step
  folds), or use Query Diagnostics. Once a step does not fold, later steps usually do not
  either.
- Order steps so foldable steps (filters, column selection, type changes, joins on the
  same source, group by) come first; put non-foldable steps last.
- Common fold breakers: merges or appends across different sources, index columns, custom M
  functions per row, some pivot/unpivot operations, certain type conversions, `Table.Buffer`,
  and some native-query patterns (verify per connector).
- Folding is connector-dependent. Relational databases fold well; flat files and many
  web connectors do not fold.
- Incremental refresh depends on folding the `RangeStart`/`RangeEnd` filter to the source.
- Merges across different sources can trigger Formula.Firewall errors related to data privacy
  levels. Prefer to stage each source separately, then combine, and set privacy levels
  consciously; do not disable privacy checks just to remove the error without
  understanding the data-exposure implications.

### A7. Merges, appends, and combining files

- **Merge (join):** pick the correct join kind (left outer to enrich, inner to restrict,
  anti to find non-matches). Join on keys with the same data type. Expand only needed columns.
  Check row counts before and after: an unexpected increase indicates duplicate keys on the
  right side.
- **Append:** ensure column names and types align; the result takes the union of columns.
- **Combine files from a folder:** use a sample-file function, filter to the intended file
  pattern and sheet, and handle schema drift (extra or missing columns). Keep the source
  file name/modified date column if needed for auditing.
- Prefer doing a join in the source or model relationships rather than merging large fact
  tables in Power Query; relationships are usually cheaper than a physical merge.

### A8. Error handling

- Convert at the point of risk: `try ... otherwise` for conversions that may fail; return
  `null` and count failures in a data-quality check instead of silently dropping rows.
- Use `Table.SelectRowsWithErrors` to inspect error rows and `Table.RemoveRowsWithErrors` or
  `Table.ReplaceErrorValues` to handle them once the cause is understood.
- Handle source unavailability at refresh with Service-level failure notifications; M code
  should not hide failures.
- Do not use error suppression to make a refresh pass when row loss would change results.

### A9. Loading strategy and refresh efficiency

- Load only tables the model uses; decide load by each query's purpose, not its folder
  (`power-query-organisation.md` section 5).
- Reduce columns and rows before load; reduce precision where business-acceptable.
- Incremental refresh for large, append-heavy fact tables: needs `RangeStart`/`RangeEnd`
  Date/Time parameters, a foldable filter on a date column, and an incremental refresh policy.
  Availability of some related features (for example real-time partitions, XMLA-based
  management) depends on license/capacity; verify before recommending.
- Dataflows or a shared semantic model can centralise shared preparation and reduce
  duplicate loads (availability depends on license and tenant settings).
- Test refresh time, not just preview speed; the editor preview does not reflect full refresh cost.

### A10. Examples

Final query with a foldable pipeline (Import mode):

```
let
    Source = Sql.Database(ServerName, DatabaseName),
    SalesTable = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    SelectedColumns = Table.SelectColumns(
        SalesTable,
        {"OrderID", "OrderDate", "CustomerID", "ProductID", "Quantity", "NetUnitPrice"}
    ),
    FilteredRecentOrders = Table.SelectRows(
        SelectedColumns,
        each [OrderDate] >= #date(2020, 1, 1)
    ),
    TypedColumns = Table.TransformColumnTypes(
        FilteredRecentOrders,
        {
            {"OrderDate", type date},
            {"Quantity", Int64.Type},
            {"NetUnitPrice", Currency.Type}
        }
    )
in
    TypedColumns
```

Reusable function (text cleaning), non-loaded:

```
// fnCleanText
(InputText as nullable text) as nullable text =>
let
    CleanedText =
        if InputText = null then null
        else Text.Trim(Text.Clean(InputText))
in
    CleanedText
```

Safe conversion with an audit column:

```
AddedNetAmount = Table.AddColumn(
    PreviousStep,
    "Net Amount",
    each try Number.From([Raw Amount]) otherwise null,
    type nullable number
)
```

Tip: the first example hardcodes a date for illustration only; in a real solution use a
parameter or an incremental refresh policy.

---

## Part B. Data modelling and semantic model design

### B1. Star schema

- Organise tables as fact tables (events/measurements, many rows, numeric measures, foreign
  keys) surrounded by dimension tables (descriptive attributes, fewer rows, unique key).
- Relationships run one-to-many from dimension to fact, single direction (dimension filters
  fact).
- Avoid snowflaking (dimension chained to dimension) unless the benefit is clear; flatten
  dimensions into one table where reasonable.
- Avoid wide "one big table" models that mix grains; they cause incorrect totals and poor
  compression.
- Never mix different grains in a single fact table. Create separate fact tables
  (for example Sales and Budget) joined through shared dimensions.

### B2. Granularity

- State the grain of every fact table in one sentence ("one row per order line").
- Choose the lowest grain that the business questions need; coarser grain saves space but
  prevents detail.
- Budget/target data at a coarser grain (monthly, by region) needs a shared dimension at that
  level, or the measure must handle the grain mismatch explicitly.

### B3. Keys

- Use single-column keys. Surrogate integer keys compress and join best; avoid composite
  keys (build a single key upstream if needed).
- The dimension key must be unique and non-null; check for duplicates before relating.
- Hide key columns from report view; they exist for relationships, not for users.
- Handle unmatched facts: add an "Unknown" member to dimensions upstream rather than
  relying on the blank member.

### B4. Relationships

| Aspect | Guidance |
|---|---|
| Cardinality | Prefer one-to-many. One-to-one usually means the tables should merge. Many-to-many (native) is for genuine cases; understand its filtering semantics first. |
| Filter direction | Single by default. Bidirectional only when required, kept to specific cases, and tested; it can create ambiguity and slow queries. |
| Active vs inactive | Only one active relationship between two tables. Extra paths are inactive and used in measures with `USERELATIONSHIP`. |
| Referential integrity | Same-source relationships can be flagged as assuming referential integrity (DirectQuery), enabling inner joins; only when the data guarantees it. |
| Ambiguity | Avoid multiple filter paths between two tables. |
| Security | Relationships interact with RLS; test roles end to end. |

Role-playing dimensions (for example Order Date, Ship Date, Due Date all using Date):
- Option 1: one Date table with one active and several inactive relationships, switched with
  `USERELATIONSHIP` in measures. Fewer tables; measures must say which date they use.
- Option 2: separate Date tables per role (`Order Date`, `Ship Date`). Easier slicing by
  each date at the same time; more tables to maintain.
Choose by whether users need to slice by several dates in the same visual.

### B5. Date tables

- Provide a dedicated Date table with one row per day, a contiguous range covering all data
  (full calendar years), and a unique Date column of type Date.
- Mark it as the date table (Power BI uses this for time-intelligence functions).
- Include attributes: year, quarter, month number and name, week, day of week, fiscal year
  and period, and flags such as `Is Current Month`, `Is Weekday`. Sort month names by month
  number with Sort by Column.
- Relate every date column in facts you want time-filtered to the Date table.
- Turn off Auto date/time (a global and per-file setting) to avoid hidden date tables that
  waste memory, and use the explicit Date table.
- Source a date table from the warehouse if one exists, or build it in Power Query or DAX
  (`CALENDAR` / `CALENDARAUTO`; `CALENDARAUTO` depends on data ranges, so prefer explicit
  bounds in production).

### B6. Bridge tables and many-to-many

- Use a bridge (junction) table to resolve a genuine many-to-many (for example customers and
  accounts). Each side relates one-to-many to the bridge.
- Filter propagation across a bridge often needs bidirectional filtering on one relationship
  or a measure using `CROSSFILTER`/`TREATAS`. Test totals carefully; non-additivity
  surprises are common.
- Consider whether a native many-to-many relationship is simpler and sufficient.

### B7. Measures versus calculated columns

| | Measure | Calculated column |
|---|---|---|
| Evaluated | At query time, in filter context | At refresh, per row, stored |
| Memory | None stored | Increases model size |
| Use for | Aggregations, ratios, time intelligence | Slicing, grouping, sorting, relationship keys |
| Responds to slicers | Yes | No (fixed per row) |

Prefer measures. Prefer computing columns upstream (source or Power Query) over DAX
calculated columns, because upstream columns compress better and do not slow model refresh.

### B8. Storage modes

| Mode | Characteristics | Considerations |
|---|---|---|
| Import | Data copied into the in-memory columnar engine; fastest queries | Refresh required; model size limits depend on license/capacity |
| DirectQuery | Queries sent to the source at run time; always current | Slower; depends on source performance; some DAX/M features limited; heavy load on source |
| Dual | Table can act as Import or DirectQuery depending on query | Typically used for dimensions in composite models |
| Composite | Mix of Import and DirectQuery tables | Care with relationships across storage modes (limited relationships) |
| Direct Lake | Reads Delta tables from a Fabric lakehouse/warehouse directly | Fabric capacity and specific setup required; verify availability and fallback behavior |
| Live connection | Report connects to a published semantic model | Model changes happen in the source model |

Default to Import unless there is a requirement (data volume beyond limits, real-time
freshness, security rules) that justifies another mode. Aggregation tables can accelerate
DirectQuery/composite models; they add complexity, so use them only with measured need.
Size limits and refresh frequency limits vary by license; verify against current Microsoft
documentation before committing to a design.

### B9. Semantic model organisation and hygiene

- Hide key columns, helper columns, and raw columns used only in measures.
- Set **Format string** on every measure; set **Summarize by** to None for non-additive
  columns (keys, years, IDs); set **Data category** where relevant (geography, URL).
- Use **Sort by column** for month names and similar attributes.
- Use **display folders** to organise measures; use a hidden measure table or put measures
  on their natural fact table (be consistent). Query groups, model tables, and display
  folders are different mechanisms (`power-query-organisation.md` section 6).
- Provide **descriptions** on tables, key columns, and every measure.
- Define **hierarchies** for drill paths.
- Consider turning off implicit measures (Discourage implicit measures) so report authors use
  governed measures; required when using calculation groups.
- Remove unused columns and tables; they cost memory and clutter the field list.
- Use perspectives to present subsets of a large model if useful (availability varies).
- Keep business logic in the model, not scattered across report-level measures, so
  multiple reports stay consistent (use shared semantic models for this).

### B10. Explaining modelling decisions

For each significant decision, state the choice, the alternatives, and the impact on
performance, correctness, and maintainability. Example:

> Decision: separate Order Date and Ship Date relationships (one active, one inactive).
> Impact: single Date table keeps the model small; the Ship Date measures must use
> USERELATIONSHIP. Correctness: totals by Order Date unaffected. Maintainability: measure
> names must say which date they use.
