# Performance Optimisation and Data Validation

# Part A. Performance

## A1. Principle

Identify the likely bottleneck before recommending changes. Measure first, change one
thing at a time, and measure again. Do not optimise by guesswork or add complexity for
unmeasured gains.

## A2. Locate the layer

| Layer | Typical symptoms | How to confirm | Tools |
|---|---|---|---|
| Data source | Slow refresh while Power Query steps are light; DirectQuery visuals slow | Time the native query directly in the source; check execution plans and indexes | Source tooling, Query Diagnostics, SQL profiler |
| Power Query | Long refresh, folding broken, high memory use during refresh | Check folding on each step; Query Diagnostics; refresh duration per query | Power Query View Native Query, Query Diagnostics, Service refresh history |
| Semantic model | Large file/memory use, slow queries across many measures, slow refresh processing | Inspect column sizes and cardinality; relationship design | VertiPaq Analyzer (DAX Studio / Tabular Editor), model view |
| DAX | One visual or measure slow while others are fine | Isolate the visual's query; check formula-engine vs storage-engine time | Performance Analyzer, DAX Studio (server timings) |
| Report rendering | Slow page load with fast queries; many visuals; large tables; heavy custom visuals | Performance Analyzer shows visual display time vs query time | Performance Analyzer |
| Capacity / service | Slow only when many users or at certain times; throttling | Capacity metrics; compare with Desktop timings | Capacity metrics app, Service monitoring |

If Desktop is fast but the Service is slow, suspect capacity load, gateway, data-source
latency, or concurrent usage, not only the model.

## A3. Semantic model size and cardinality

- Remove unused columns and tables; do not load columns "just in case".
- Reduce high-cardinality columns: split Date/Time into Date and Time, round decimals,
  remove unnecessary GUIDs or free-text fields.
- Use numeric surrogate keys instead of long text keys.
- Avoid calculated columns where upstream computation is possible.
- Turn off Auto date/time and use one explicit Date table.
- Use the appropriate data types (integers, fixed decimal, date).
- Consider aggregation tables or summary fact tables if detail is rarely needed.
- Check sort-by-column dependencies; they are cheap but note them.
- Hide, not delete, columns needed only for relationships if they are required.

## A4. DAX performance

See `dax-standards.md` section 11. Main points: variables for repeated work, column
predicates in `CALCULATE`, simple aggregators over iterators, avoid context transition
in large iterations, avoid unnecessary bidirectional filters, check server timings.

## A5. Power Query and refresh performance

- Preserve query folding; move non-foldable steps to the end or upstream.
- Remove columns and filter rows early.
- Avoid duplicate source reads and unneeded buffering.
- Use incremental refresh for large append-heavy tables when supported by the license/
  capacity; verify requirements.
- Schedule refreshes outside peak source usage; stagger large refreshes.
- Reduce the number of tables and the volume loaded.

## A6. Visual and report rendering

- Reduce visuals per page; move detail to drill-through.
- Avoid visuals plotting very many points or categories; limit with Top N or filters.
- Limit table/matrix size and avoid hundreds of fields in one visual.
- Reduce cross-visual interactions, and consider "Apply" buttons for slicers or query
  reduction options on busy pages.
- Prefer built-in visuals; test custom visuals.
- Avoid large images or complex backgrounds.
- Review default page filters so the initial load is not "everything".

## A7. Storage mode considerations

- Import is generally fastest; DirectQuery performance is dominated by the source and the
  number/complexity of queries.
- Composite models: use Dual for shared dimensions to avoid slow cross-source joins.
- DirectQuery tuning: index and optimise the source, reduce visuals, simplify measures,
  and consider aggregations.
- Direct Lake behaviour (including fallback) depends on Fabric configuration; verify.

## A8. Diagnosis report format

For each finding: layer, evidence (timing, size, query), likely cause, proposed change,
expected effect, and how to verify. Distinguish measured findings from inferences.
Rank by expected benefit and effort.

---

# Part B. Data validation and reconciliation

A dashboard that looks plausible can still be wrong. Validate against an independent source
of truth before declaring a report correct.

## B1. What to validate

| Area | Check |
|---|---|
| Row counts | Source rows vs model rows after filters and transformations |
| Aggregates | Source SUM/COUNT vs measure result, at several grains |
| KPI logic | Hand-calculate each KPI for a sample period and compare |
| Nulls and blanks | Count of null keys, null measures; blank vs zero handling |
| Duplicates | Duplicate keys on dimension tables; duplicate fact rows |
| Missing records | Records in source absent from the model (filters, failed conversions, join drops) |
| Date boundaries | First and last dates; inclusive/exclusive end dates; time zones; partial periods |
| Relationship integrity | Fact keys with no matching dimension row; dimension key uniqueness |
| Filter behaviour | Slicer selections, cross-filtering, drill-through, totals vs sum of rows |
| Security | RLS roles return expected rows for sample users; no leakage |
| Differences | Explain every difference between source and report |

## B2. Approach

1. Define the expected figure independently (a SQL query, source report, or manual calculation).
2. Compare at the total level, then at each key dimension level (by month, by region), then
   at a sample of individual records.
3. Investigate any difference down to its cause (filter, join, type conversion, timing,
   definition).
4. Record the validation results, the reference used, and the date of the check.
5. Re-run after model, refresh, or logic changes.

## B3. Example SQL (illustrative; adapt table and column names)

Row count and total:

```sql
SELECT COUNT(*) AS RowCount, SUM(Quantity * NetUnitPrice) AS SalesAmount
FROM dbo.Sales
WHERE OrderDate >= '2025-01-01' AND OrderDate < '2026-01-01';
```

Duplicate keys in a dimension:

```sql
SELECT CustomerID, COUNT(*) AS Occurrences
FROM dbo.Customer
GROUP BY CustomerID
HAVING COUNT(*) > 1;
```

Fact rows with no matching dimension row:

```sql
SELECT COUNT(*) AS OrphanRows
FROM dbo.Sales AS s
LEFT JOIN dbo.Customer AS c ON s.CustomerID = c.CustomerID
WHERE c.CustomerID IS NULL;
```

Monthly totals to compare with a monthly table or chart:

```sql
SELECT YEAR(OrderDate) AS OrderYear, MONTH(OrderDate) AS OrderMonth,
       SUM(Quantity * NetUnitPrice) AS SalesAmount
FROM dbo.Sales
GROUP BY YEAR(OrderDate), MONTH(OrderDate)
ORDER BY OrderYear, OrderMonth;
```

Use the dialect of the actual source. Apply the same filters, exclusions, and time basis
that the KPI definition specifies.

## B4. Example DAX queries (run in DAX Studio or the Desktop query view)

```dax
EVALUATE
ROW (
    "Row Count", COUNTROWS ( Sales ),
    "Sales Amount", [Sales Amount],
    "Distinct Customers", DISTINCTCOUNT ( Sales[Customer Key] )
)
```

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    'Date'[Month Number],
    "Sales Amount", [Sales Amount]
)
ORDER BY 'Date'[Year], 'Date'[Month Number]
```

Compare these outputs with the SQL results. Differences point to filters, relationships,
or type conversions. Check totals separately from row values; non-additive measures
legitimately differ.

## B5. Common causes of mismatches

- Different date basis (order date vs ship date) or time zone.
- Filters applied in the source report but not the model, or the reverse.
- Rows lost in Power Query (type-conversion errors, inner joins, filter steps).
- Duplicate dimension keys inflating a merge or relationship.
- Unmatched fact keys falling into the blank dimension member.
- Currency or unit differences; rounding applied at different stages.
- Distinct counts or ratios summed across levels.
- RLS or slicer filters active in the report but not in the comparison query.
- Stale refresh: report data older than the source.

## B6. Reporting validation results

State: what was checked, the reference, expected vs actual, the difference and its cause,
and whether it is resolved, accepted, or open. Do not state a report is "validated"
without evidence of the comparison.
