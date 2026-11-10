# Power BI Naming Conventions

Do not apply one convention to every object. Choose by audience and technical constraint:

- **End-user-facing objects** (report, pages, visuals, tables/columns/measures that appear in
  the field list): business-friendly, readable, spaces allowed.
- **Developer-facing objects** (DAX variables, Power Query steps/parameters/functions, staging
  queries): compact, predictable, no spaces where spaces force quoting.

Consistency matters more than the specific choice. If a project already has a convention,
follow it and say so. Where a project supplies a naming standard, it overrides this file.

General rules for all names:
- Use business terms the audience uses; avoid source-system codes (`CUST_MST_01`).
- Avoid abbreviations unless universally understood (`YTD`, `PY`, `ID`, `KPI`, `%`).
- Use one term per concept across the whole solution (do not mix Client/Customer).
- Avoid special characters that need escaping (`'`, `"`, `[`, `]`) in table, column, and
  measure names; they complicate DAX and TMDL.
- No version numbers, dates, or owner names in object names (`Sales v2`, `Report_Final`).
- Use singular or plural consistently by object class (see tables below).

## 1. Report and visualization objects

| Object | Convention | Correct | Incorrect | Why |
|---|---|---|---|---|
| Report title | Title Case, business purpose, no "Report"/version | Sales Performance Overview | sales_report_v3_FINAL | Seen by end users; stable across versions |
| Page name | Title Case, short noun phrase | Regional Performance | Page 1 | Appears in navigation and tab order |
| Drill-through page | `<Subject> Detail`, hidden | Customer Detail | DT_cust | Clear destination from the right-click menu |
| Tooltip page | `Tooltip - <Subject>`, hidden | Tooltip - Product Summary | Page 7 | Easy to identify in the page list and keep hidden |
| Visual title | Descriptive: measure `by` dimension, or trend wording | Revenue by Region; Monthly Revenue Trend | Chart1; Bar chart | States what is shown; helps screen readers |
| KPI card title | The metric name (with period if relevant) | Net Revenue (YTD) | Card | Unambiguous reading |
| Slicer title | The business term of the field | Fiscal Year | Date[FY] | Matches the audience's vocabulary |
| Bookmark | `<Group> - <State>` | Metric Toggle - Revenue | Bookmark 12 | Groups related states; self-explanatory in the pane |
| Navigation button / label | Verb or destination, short | Overview; Back to Summary | btn_nav1 | Users read it |
| Selection pane name (visual/shape) | `<Purpose> - <Type>` | Revenue by Region - Bar Chart | Rectangle 5 | Needed for bookmarks, accessibility, and maintenance |

Visual titles: prefer plain descriptive titles by default. Insight titles ("Revenue fell 8%
in the West") are appropriate on narrative/executive pages and should be driven by a measure
so they stay true as data changes.

## 2. Semantic model objects

| Object | Convention | Correct | Incorrect | Why |
|---|---|---|---|---|
| Semantic model | Title Case, business domain | Sales Analytics | Dataset_new | Shared across reports; users discover it by name |
| Dimension table | Singular business noun | Customer, Product, Date | DimCustomers, tblCust | Field list reads naturally |
| Fact table | Business event or process noun | Sales, Orders, Inventory Snapshots | FactSalesTable | Describes grain/event |
| Bridge table | Combination of the two sides | Customer Account | Bridge1 | Shows what it connects |
| Helper / disconnected table | Purpose noun, hidden if not for users | Metric Selector | Table1 | Clarifies intent |
| Measure table (if used) | Leading underscore to sort first | _Measures | Measures2 | Optional; display folders are the alternative. A semantic-model object, not a Power Query utility query (`power-query-organisation.md` section 6) |
| Column (user-facing) | Title Case with spaces | Order Date; Customer Name | order_dt; CustomerName_ | Business-friendly |
| Key column | Entity + `Key` or `ID`, hidden | Customer Key | cust_id_fk | Marks relationship columns; hidden from report authors |
| Boolean column | Question-like or state wording | Is Active; Has Discount | flag1 | Reads as a filter |
| Measure | Title Case with spaces; base + qualifier | Sales Amount; Sales Amount PY | sum_sales; Total Sales Measure | Predictable, searchable |
| Display folder | Title Case; `\` for sub-levels | Sales\Time Intelligence | folder1 | Organises the field list |
| Calculated column | Same as a column | Order Age Days | calc_col_1 | Users cannot tell it apart; that is intended |
| Calculated table | Same as a table; note origin in description | Date | CalcTable1 | Model consumers see only the name |
| Hierarchy | Names the drill path | Geography; Product Category | Hier1 | Appears as a field |
| Relationship | Not named in the UI; describe as `Fact[Key] -> Dimension[Key]` in docs | Sales[Customer Key] -> Customer[Customer Key] | (n/a) | The UI shows columns, not names (TMDL stores a generated name) |
| Perspective | Title Case audience/subject | Finance View | persp2 | Scoped field list |
| Calculation group | Purpose noun; items as the variants | Time Calculation: Current, YTD, PY, YoY % | CG1 | Items appear in visuals |

Measure suffix vocabulary (use consistently):

| Suffix | Meaning |
|---|---|
| YTD / QTD / MTD | Year/quarter/month to date |
| PY / PQ / PM | Prior year/quarter/month |
| YoY % / YoY Change | Year-over-year percentage / absolute change |
| % of Total | Share of a parent total |
| Avg / Count / Min / Max | Aggregations (put at the end or after the base noun: `Order Count`, `Average Order Value`) |
| Target / Budget / Forecast | Comparison baselines |

Keep the base name identical across variants so they sort and read together:
`Sales Amount`, `Sales Amount YTD`, `Sales Amount PY`, `Sales Amount YoY %`.

Helper measures not meant for report authors: prefix with `_` and hide (`_Selected Year`).

Dimension vs fact prefixes: business-facing models read best without `Dim`/`Fact`. In
engineering-heavy teams, prefixes (`Dim Customer`, `Fact Sales`) are acceptable. Choose one
approach per model and apply it to every table.

## 3. DAX naming

| Object | Convention | Correct | Incorrect | Why |
|---|---|---|---|---|
| DAX variable | PascalCase, no spaces (spaces are not allowed), descriptive | SalesCurrent; SalesPriorYear; SelectedYear | x; a1; var_sales | Self-documenting inside long formulas |
| Boolean variable | Question wording | IsCurrentYear | flag | Readable in IF/SWITCH |
| Table variable | Plural/descriptive | FilteredCustomers | t | Signals it holds a table |
| Reusable pattern | Base measure + suffix; calc group for many variants | Sales Amount YTD | Sales YTD v2 | Predictable family |

Rules:
- Avoid variable names that duplicate table, column, or measure names (ambiguity).
- Qualify column references (`Sales[Quantity]`); never qualify measure references (`[Sales Amount]`).
- Name the thing it returns, not how it is computed (`SalesPriorYear`, not `CalcDateAdd`).

## 4. Power Query naming

Loaded queries become model tables, so they follow the model rules above. Queries that
are not shown to report authors are developer-facing and may use compact names.

Query groups, layer prefixes (`fn`, `stg_`, `tr_`), classification, and load behavior are
defined in `power-query-organisation.md`; this section lists the naming rules only.

| Object | Convention | Correct | Incorrect | Why |
|---|---|---|---|---|
| Final (loaded) query | Business table name, no prefix | Sales; Customer | Query1; Sales_Final_v2 | Becomes the table name |
| Staging query | `stg_` + source/entity | stg_SalesOrders | Source1 | Marks the raw-ingestion layer wherever it is referenced |
| Transformation query | `tr_` + purpose | tr_SalesOrdersEnriched | Copy of Sales | Marks the intermediate layer |
| Parameter | PascalCase, descriptive, no spaces, no prefix | ServerName; DatabaseName; StartDate | param1; p | Easier to reference and to set in the Service |
| Function | `fn` + verb phrase | fnCleanText; fnGetPage | Function1; clean | Recognisable as a callable |
| Query group (folder) | Title Case, layer or role | Configuration; Functions; Staging; Transformations; Model Tables; Support | New Group | Shows data flow at a glance |
| Step name | Describe the effect | RemovedBlankRows; FilteredActiveCustomers | Custom1; Changed Type3 | The applied-steps pane is the query's documentation |

Notes:
- Step names with spaces are valid (the UI generates `#"Changed Type"`). In hand-written M,
  prefer PascalCase to avoid `#"..."` quoting. Be consistent within a query.
- `RangeStart` and `RangeEnd` are the required parameter names for incremental refresh;
  do not rename them.
- Prefixes describe what a query is, never whether it loads. Load is decided by purpose
  (`power-query-organisation.md` section 5). Prefixes apply to developer-facing queries only;
  loaded model tables use business names.

## 5. Consistency checklist

- [ ] The same business concept has the same name in the model, measures, and visuals.
- [ ] Measure names in one family share the same base name.
- [ ] Key columns hidden; their names follow the `<Entity> Key` pattern.
- [ ] Visual titles and slicer titles use the same vocabulary as the field names.
- [ ] No default names remain (`Table1`, `Page 1`, `Chart1`, `Query1`, `Custom1`).
- [ ] Display folders group measures logically; hidden helpers are prefixed `_`.
- [ ] Branding-related names (theme file) come from the project, not from this skill.
