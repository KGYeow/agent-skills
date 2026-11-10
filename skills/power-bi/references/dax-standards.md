# DAX Development Standards

## 1. Deliverable format for any measure created or modified

Always provide all four items:

1. **Recommended name** (see `naming-conventions.md`).
2. **Complete DAX expression**, formatted.
3. **Description** (suitable for the model's Description property).
4. **Expected behavior**: what it returns in common contexts, how it behaves with blanks,
   zero denominators, and different filters; stated assumptions and limitations.

Template:

````
Name: Sales Amount YoY %

DAX:
```dax
Sales Amount YoY % =
VAR SalesCurrent = [Sales Amount]
VAR SalesPriorYear = [Sales Amount PY]
RETURN
    DIVIDE ( SalesCurrent - SalesPriorYear, SalesPriorYear )
```

Description: Percentage change in sales amount versus the same period in the prior year.

Expected behavior: Returns blank if there is no prior-year sales (division guarded by
DIVIDE). Respects the active Date filter; requires a marked Date table.
Assumptions: [Sales Amount] and [Sales Amount PY] exist; format as percentage.
````

Do not produce this full format for a conceptual DAX question; answer the question and show
the relevant expression.

## 2. Formatting and style

- One expression per measure; name, `=`, newline, indented body.
- Function names in UPPERCASE; a space after the function name and inside parentheses
  (the common formatter style): `CALCULATE ( [Sales Amount], 'Date'[Year] = 2025 )`.
- One argument per line for long calls; indent four spaces.
- `VAR` lines at the top, then `RETURN`; one blank line between logical blocks if long.
- Comments: `//` for single lines, `/* ... */` for blocks; explain intent, not syntax.
- Qualify column references (`Table[Column]`); never qualify measures (`[Measure]`).
- Quote table names with spaces or reserved words (`'Date'`, `'Sales Order'`).
- Use a formatter (DAX Formatter, DAX Studio, Tabular Editor) as the project's standard.

Example of readable structure:

```dax
Average Order Value =
VAR OrderTotal = [Sales Amount]
VAR OrderCount = [Order Count]
RETURN
    DIVIDE ( OrderTotal, OrderCount )
```

## 3. Variables

- Use `VAR` to avoid repeating an expression and to name intermediate results.
- A variable is evaluated once, in the filter context where it is defined, and not
  re-evaluated later in `RETURN` even if the context changes there. Capture values
  deliberately before changing context.
- Variables can hold scalars or tables.
- Do not wrap every trivial expression in a variable; use them where they clarify or save work.
- Names: see `naming-conventions.md` (PascalCase, descriptive).

## 4. Filter context, row context, and context transition

- **Filter context:** the set of filters from slicers, visuals, rows/columns, and CALCULATE
  that determines which rows an expression sees.
- **Row context:** "the current row" inside an iterator (`SUMX`, `FILTER`) or a calculated
  column. Row context does not filter other tables by itself.
- **Context transition:** when `CALCULATE` (including an implicit one from referencing a
  measure) runs inside a row context, the current row's column values become filters.
  Referencing a measure inside an iterator therefore evaluates it for each row with that
  row's values as filters. This is powerful and often the cause of both correct results
  and slow queries.
- In a calculated column, referencing a measure triggers context transition; in a measure,
  referencing a column directly outside an aggregation function is an error.

## 5. CALCULATE and filter modification

- `CALCULATE ( <expression>, <filter>, ... )` evaluates the expression in a modified
  filter context.
- Filter arguments replace existing filters on the columns they reference, unless wrapped
  in `KEEPFILTERS`.
- Boolean filter arguments on a single column (`'Date'[Year] = 2025`) are the preferred,
  efficient form. Complex multi-column conditions need `FILTER`.
- Filter modifiers: `ALL`, `ALLEXCEPT`, `ALLSELECTED`, `REMOVEFILTERS` (clearer name used as
  a filter modifier), `KEEPFILTERS`, `USERELATIONSHIP`, `CROSSFILTER`, `TREATAS`.
- Prefer filtering columns over filtering whole tables: avoid `FILTER ( Sales, ... )` over a
  large fact table when a column predicate works.
- Be explicit when removing filters: say which columns, not whole tables, to avoid wiping
  security-relevant or unrelated filters.

Common patterns:

```dax
Sales Amount All Regions =
CALCULATE ( [Sales Amount], REMOVEFILTERS ( Region ) )
```

```dax
Sales Amount % of Total =
DIVIDE (
    [Sales Amount],
    CALCULATE ( [Sales Amount], REMOVEFILTERS ( Product ) )
)
```

`ALLSELECTED` keeps filters coming from outside the visual (for example slicers) while
removing the visual's own row/column filters; use it for share-of-visible-total.

## 6. Iterators

- Iterators (`SUMX`, `AVERAGEX`, `MAXX`, `MINX`, `COUNTX`, `RANKX`, `FILTER`, `ADDCOLUMNS`)
  evaluate an expression per row.
- Use plain aggregators (`SUM`, `AVERAGE`, `MIN`, `MAX`, `COUNT`, `DISTINCTCOUNT`) when a
  single column is aggregated; they are simpler and generally faster.
- Use iterators when the row-level expression needs multiple columns
  (`SUMX ( Sales, Sales[Quantity] * Sales[Net Unit Price] )`).
- Iterate over the smallest table that expresses the logic (for example iterate over
  `VALUES ( Customer[Customer Key] )`, not the full fact table).
- Avoid nested iterators over large tables and heavy logic inside iterators; they multiply
  cost.

## 7. Time intelligence

Requirements: a proper Date table (contiguous, marked as date table) and relationships from
fact date columns to it. Pass the Date table's date column, not a fact date column.

```dax
Sales Amount YTD =
TOTALYTD ( [Sales Amount], 'Date'[Date] )
```

Fiscal year ending 30 June (year-end date as the optional argument):

```dax
Sales Amount FYTD =
TOTALYTD ( [Sales Amount], 'Date'[Date], "6/30" )
```

```dax
Sales Amount PY =
CALCULATE ( [Sales Amount], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

```dax
Sales Amount Rolling 12M =
CALCULATE (
    [Sales Amount],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH )
)
```

Guidance:
- Other useful functions: `DATESYTD`, `DATESMTD`, `DATEADD`, `PARALLELPERIOD`,
  `PREVIOUSMONTH`, `DATESBETWEEN`, `EOMONTH`.
- Decide how to treat the current incomplete period versus prior periods (like-for-like or
  not) and state it. A common safeguard is to limit comparisons to dates with data.
- Time-intelligence functions return a set of dates; they respect the date-table
  relationship in the model. A blank or wrong result usually indicates a missing/unmarked
  date table, a gap in dates, or a relationship on the wrong column.
- Document which date drives each measure when more than one date exists.

## 8. Dynamic and conditional measures

- Use `SWITCH ( TRUE (), ... )` for multi-branch conditions; keep branches readable.
- Use `SELECTEDVALUE ( Column, AlternateResult )` to read a single selection safely.
- Use `ISINSCOPE`, `HASONEVALUE`, `ISFILTERED` to change behavior by hierarchy level or
  filter state; keep the logic explicit and tested at each level.
- **Dynamic measure selection:** a disconnected selector table plus a `SWITCH` over the
  selected value; or **field parameters** (a Desktop feature) to swap fields/measures in
  visuals; or **calculation groups** for applying one calculation (for example YTD, PY)
  across many measures. Calculation groups require authoring in Tabular Editor or the
  model view (availability depends on version) and typically require implicit measures to
  be disabled. Do not introduce them unless there are many repeated variants.

Dynamic title:

```dax
Sales Overview Title =
"Sales Amount for " & SELECTEDVALUE ( 'Date'[Year], "All Years" )
```

Dynamic measure selector (illustrative):

```dax
Selected Metric =
SWITCH (
    SELECTEDVALUE ( 'Metric Selector'[Metric] ),
    "Sales Amount", [Sales Amount],
    "Order Count", [Order Count],
    "Average Order Value", [Average Order Value],
    BLANK ()
)
```

## 9. Error and blank handling

- Use `DIVIDE ( numerator, denominator [, alternate] )` instead of `/`; it handles zero and
  blank denominators and returns blank by default.
- Return `BLANK ()` when there is nothing to show; visuals then omit the row instead of
  showing zeros or clutter. Return `0` only when zero is a meaningful business value.
- Avoid `IFERROR` as a habit; it can hide logic errors and cost performance. Prevent the
  error (guard the cause) instead.
- `COALESCE ( [Measure], 0 )` converts blank to 0; use deliberately, because it can force
  rows with no data to appear.
- Remember: `BLANK () = 0` is true in comparisons; use `ISBLANK` when the distinction matters.

## 10. Reusable calculation patterns

- Build a **base measure** once (`Sales Amount`) and reference it in variants
  (`[Sales Amount PY]`). Do not repeat the base logic in each variant.
- Keep a **measure dependency chain** shallow and documented.
- Where business definitions have conditions (exclude cancelled orders), put them in the
  base measure or the model (a filter column), not scattered.
- Where the same transformation applies to many measures (YTD, PY, YoY), consider a
  calculation group instead of dozens of measures.

Common measure family:

```dax
Sales Amount =
SUMX ( Sales, Sales[Quantity] * Sales[Net Unit Price] )

Order Count =
DISTINCTCOUNT ( Sales[Order ID] )

Average Order Value =
DIVIDE ( [Sales Amount], [Order Count] )

Customer Count =
DISTINCTCOUNT ( Sales[Customer Key] )
```

Distinct counts are non-additive: totals will not equal the sum of rows. Say so in the
description.

## 11. DAX performance

- Look for repeated work: capture subexpressions in variables.
- Prefer simple aggregations and column-based filters over table filters.
- Avoid high-cardinality iterators and row-by-row conditional logic over millions of rows.
- Avoid bidirectional filtering and unneeded context transition.
- Check query plans and timings in DAX Studio (server timings: storage engine vs formula
  engine). A high formula-engine share suggests the calculation logic is the cost;
  a high storage-engine share suggests data volume/model shape.
- Use Performance Analyzer in Power BI Desktop to see which visual's DAX query is slow, then
  copy that query into DAX Studio.
- Measure before and after; do not "optimise" without a baseline.
- Do not trade away correctness or readability for micro-optimisations.

## 12. Reviewing existing DAX

Flag, with the measure name and reason:

| Issue | Why it matters |
|---|---|
| `/` instead of `DIVIDE` | Division-by-zero errors |
| `IFERROR` wrapping everything | Hides real errors, slow |
| `FILTER ( Table, ... )` on whole tables inside `CALCULATE` | Slower and can change filter semantics |
| Repeated subexpressions | Use variables |
| Hardcoded years, IDs, or text | Breaks as data changes; use model columns or parameters |
| Calculated columns doing aggregation-like work | Memory and refresh cost |
| Nested iterators over large tables | Multiplicative cost |
| Measures without descriptions or format strings | Maintainability and presentation |
| Inconsistent names within a measure family | Discoverability |
| Business logic duplicated in several measures | Risk of divergence |

State whether each issue is confirmed from the expression or inferred, and propose the fix
without assuming it has been applied.

## 13. Assumptions and limitations to state

Always call out, when relevant: required Date table, required relationships, expected data
types, treatment of blanks, behavior at totals and subtotals, non-additivity, dependence on
visual-level filters, and any feature that depends on version or license.
