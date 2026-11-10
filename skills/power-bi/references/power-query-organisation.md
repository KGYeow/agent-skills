# Power Query Organisation: Query Groups, Classification, Naming, and Load

How to structure queries in the Power Query Editor so the solution stays readable as it
grows. This file is the single home for query grouping, query classification, layer
prefixes, and load behavior. Related files:

- `naming-conventions.md` section 4: names for steps, parameters, and model-facing queries.
- `data-preparation-and-modelling.md`: transformation, folding, and modelling practices.
- `documentation-and-governance.md` section A5: documenting queries.

## 1. What query groups are (and are not)

Query groups (folders) are an organisational feature of the Power Query Editor. They:

- Help developers find and understand queries in the Queries pane.
- Can be nested (a group inside a group).
- Do **not** control whether a query loads into the model, how it refreshes, how it is
  named in the model, or what report authors see.

Three different mechanisms organise a solution. Do not confuse them (see section 6):
query groups (Power Query Editor), model tables (what is loaded), and display folders
(fields inside the model).

**Folder placement never determines load behavior.** Decide load by the query's purpose
(section 5), then place the query in a group by its role (section 3).

## 2. Recommended groups

The groups below follow the data flow. They are a recommended starting point, not a
mandatory structure. Names used elsewhere (for example "Helpers / Functions" or
"Support / Utility") are acceptable if applied consistently; avoid `/` inside a group name,
because it reads like a path.

| Group | Contains | Typical load | Why this group exists |
|---|---|---|---|
| Configuration | Parameters (server, database, paths, `RangeStart`/`RangeEnd`, time zone offset) and small configuration queries | Off | Everything environment-specific in one place; the first thing changed when moving between environments |
| Functions | Reusable M functions and shared transformation logic | Not loadable (functions are not tables) | Separates callable logic from data; makes reuse obvious |
| Staging | Raw or minimally transformed data from source systems (select columns, set types, early filters) | Off | One place where each source object is read; downstream queries reference it instead of re-reading the source |
| Transformations | Intermediate queries that cleanse, merge, append, unpivot, or reshape | Off | Keeps business shaping out of both the raw layer and the final tables |
| Model Tables | Final queries loaded into the semantic model: facts, dimensions, bridges, the Date table, deliberate selector tables | On | The deliverable of the pipeline; mirrors what appears in the model |
| Support | Operational queries: refresh timestamp, row-count or data-quality checks, metadata | Depends on purpose | Operational content is kept separate from analytical tables |

Group names are Title Case with spaces. Optional: when there are more than about four
groups, prefix names with numbers (`1 Configuration`, `2 Functions`, `3 Staging`,
`4 Transformations`, `5 Model Tables`, `6 Support`) because the Queries pane sorts groups
alphabetically and numbers keep them in data-flow order. Skip numbering when it adds clutter.

### Proportionality rule

Create a group only when it will hold enough queries to need one. A group with one query
that will never grow is clutter. Guideline:

- Fewer than about 8 queries: usually no groups needed.
- About 8 to 30 queries: groups by layer.
- More than about 30 queries or several source systems: nested groups.

These numbers are guidelines for judgement, not limits. Also skip a layer that has nothing
to do: if a model table reads a source in a few foldable steps and nothing else reuses
that source, a separate staging query adds a layer without adding value.

## 3. Classification

### Decision order

Ask in this order and stop at the first "yes":

1. Does the query return a function? -> **Functions**.
2. Is it a parameter, or a small value or list that controls how other queries behave
   (environment, thresholds, file paths)? -> **Configuration**.
3. Is it loaded into the semantic model as part of the analytical model (fact, dimension,
   bridge, Date, selector)? -> **Model Tables**.
4. Does it read a source object and apply only minimal shaping (column selection, types,
   early filters)? -> **Staging**.
5. Does it cleanse, merge, append, or reshape data and feed other queries? ->
   **Transformations**.
6. Is it operational (refresh time, quality checks, metadata) rather than analytical? ->
   **Support**.

### Queries that could belong to several groups

| Situation | Place it in | Reason |
|---|---|---|
| A query both transforms data and is loaded as the final table | Model Tables | Classify by the role seen by the model; layering words describe steps, not the deliverable |
| A tiny lookup read directly and loaded as a dimension | Model Tables (no separate staging) | A staging query would be a pass-through |
| A mapping table (for example from a spreadsheet) used only inside merges | Staging if it is a raw read; Configuration if it is a small control list that drives behavior | Judge by whether it is data to shape or a control input; keep it unloaded |
| A mapping table that is related to other tables in the model | Model Tables | It is part of the analytical model |
| Refresh timestamp loaded to show "data as of" | Support | Operational, even though it is loaded |
| A disconnected selector table for a measure or field switch | Model Tables | It lives in the model and participates in measures |
| A function used by one query only | Inside that query as a step | A separate function is justified by reuse or by complexity |
| Auto-generated helper queries from Combine Files (sample file, parameter, transform function) | Keep them together under the original source's group or Functions; rename them meaningfully | Preserves the dependency and avoids orphaned helpers |
| A row-count or reconciliation check query | Support | Validation tooling, not analytical data |
| A Date table built in M | Model Tables | Loaded and related like any dimension |
| A query that appears to belong to two layers (reads a source and also reshapes heavily) | Split it into staging and transformation if the layers are reused; otherwise keep it as one query in its main role | Split only when it removes duplicate work or clarifies |

If a query is difficult to classify, it is often doing too much: consider splitting it.

## 4. Naming that complements the groups

Folders are visible only in the Editor. Names are visible everywhere queries are referenced
(M code, the dependency view, documentation), so a few prefixes carry layer information
where folders cannot. Prefix only when it adds clarity.

| Query class | Prefix | Use it? | Reasoning | Example |
|---|---|---|---|---|
| Function | `fn` | Yes | A function call looks like any other reference in M; the prefix flags it as callable | fnCleanText; fnGetFile |
| Staging | `stg_` | Yes, when a staging layer exists | Marks unloaded raw-layer queries wherever they are referenced | stg_SalesOrders |
| Transformation | `tr_` | Yes, when a transformation layer exists | Marks unloaded intermediate queries; shorter than `int_` and not mistaken for "integer" | tr_SalesOrdersEnriched |
| Final fact or dimension | none | No prefix | The query name becomes the model table name that users see; use business names (`naming-conventions.md` section 2) | Sales; Customer; Date |
| Parameter | none | No prefix | Parameters already display with a distinct icon and appear by value type; a descriptive name is enough | ServerName; TimeZoneOffsetHours |
| Support / utility | none | No prefix | Name describes the purpose; if loaded to the model it follows the model-facing rule | Last Refresh |

Rules:
- Prefixes are lowercase; the remainder follows the naming rule for the class (PascalCase
  for developer-facing queries, business names for model tables).
- Keep the pattern short: `<prefix>_<Entity or purpose>` and optionally a source qualifier
  when there are several sources (`stg_Crm_Accounts`).
- Do not add redundant words (`_Final`, `_New`, `_v2`, `_Copy`) or both a prefix and a
  suffix for the same information.
- Do not put `dim_` or `fact_` on loaded queries; those names are user-facing.
  Where a team chooses such a convention for the model, apply it uniformly (see
  `naming-conventions.md`).
- A prefix says what a query is. It does not decide whether the query loads. A `stg_` query
  that must be loaded is not staging; classify and rename it.
- If a project already has an established convention (for example underscores in table
  names such as `Part_Classification`), follow it consistently and note the deviation from
  the model-facing naming rule instead of mixing styles.

## 5. Load behavior and dependencies

### Load decision by purpose

| Query type | Enable load | Reason |
|---|---|---|
| Function | Not applicable (functions are not tables) | Referenced by other queries only |
| Parameter | Not applicable (a parameter is a value, not a table) | Referenced by other queries and set in the Service |
| Staging | Off | Intermediate; loading duplicates data in the model |
| Transformation | Off | Intermediate; only the final result is needed in the model |
| Final fact or dimension | On | This is what the model analyses |
| Mapping or configuration list used only in merges | Off | Needed during refresh, not in the model |
| Mapping list that must be related or shown | On (then a Model Table) | Becomes part of the model |
| Refresh timestamp shown in the report | On | A one-row table that visuals read |
| Validation or row-count check | Off by default; On only when the check is displayed or monitored | Do not ship diagnostic tables to users by accident |

Notes:
- Queries with load disabled still run during refresh when a loaded query depends on them.
  They add refresh work but no model storage. In the Queries pane they appear in italics
  (verify in your Desktop version).
- **Include in report refresh** is a separate setting from Enable load. Leave it on for
  everything that loads. Turn it off only for genuinely static reference data, and document
  it, because the table will otherwise go stale.
- Do not leave a query loaded "just in case". Every loaded table adds model size and a
  field-list entry.

### Dependency management

- Dependencies should flow one way: Configuration and Functions -> Staging -> Transformations
  -> Model Tables. Support queries stand alone or read from the layers above.
- Prefer a Model Table that references a Staging or Transformation query over one that
  references another loaded table. Referencing a loaded table is acceptable for a deliberate
  derivation (for example a distinct list built from a fact), and should be documented.
- Review **View > Query Dependencies** to check the graph. Look for: orphaned queries
  (nothing depends on them and they are not loaded), a Model Table that reads a source
  directly while a staging query for it also exists, and long chains that add no value.
- Delete queries that are unused. Dead queries confuse readers and can still run if loaded.

### Avoiding duplicated extraction

- Read each source object once, in one staging query, and reference it from the queries
  that need it. Use **Reference**, not **Duplicate**: a duplicate copies the steps and
  creates a second read plus a second maintenance point.
- A referencing query composes onto the referenced query, so foldable steps usually keep
  folding. Keep staging queries free of non-foldable steps so the benefit carries downstream.
- Referenced queries can still be evaluated once per dependent query on refresh, depending on
  the engine (verify for large sources). If several large models re-read the same heavy
  source, move the shared preparation upstream into the source, a dataflow, or a shared
  semantic model.
- Do not add transformations "for tidiness" (extra sorts, repeated type changes,
  reordering columns). Each step should have a purpose.

### Example: loaded support query

A refresh timestamp is a Support query that is **loaded**, which shows that folder and load
are independent. In the Service, the "now" functions evaluate in UTC, so use the UTC function
and convert deliberately (this example uses a fixed offset parameter and does not handle
daylight saving; verify the result in the Service):

```
let
    RefreshUtc = DateTimeZone.UtcNow(),
    RefreshLocal = DateTimeZone.SwitchZone(RefreshUtc, TimeZoneOffsetHours),
    RefreshTable = #table(
        type table [#"Last Refresh" = datetime],
        {{DateTime.From(RefreshLocal)}}
    )
in
    RefreshTable
```

Named `Last Refresh` as a model table (model-facing rule), in the Support group, load on.
`TimeZoneOffsetHours` is a Configuration parameter.

## 6. Relationship with semantic model organisation

| Mechanism | Organises | Where it lives | Visible to report authors | Affects load or results |
|---|---|---|---|---|
| Query groups | Queries | Power Query Editor | No | No |
| Enable load | Whether a query becomes a model table | Query properties | Indirectly (the table exists or not) | Yes |
| Model tables | The data loaded into the model | Model view | Yes | Defines the model |
| Display folders | Measures, columns, and hierarchies inside the field list | Model properties | Yes | No |
| Hidden flag | Whether a field or table appears in the field list | Model properties | Hides it | No |
| Perspectives | Subsets of the model for a given audience | Model | Yes (when selected) | No |

Use each for its own job: query groups for development structure, model tables for
analytical structure, display folders for the field list.

### The `_Measures` table

A table named `_Measures` (or similar) is a **semantic-model** organisation device: it holds
measures so authors find them in one place. It is not a Power Query utility query.

- Document it under semantic model organisation (a table with role "Helper / measure
  container"), not under Power Query groups.
- Ways to create it: a DAX calculated table (for example
  `_Measures = ROW ( "Placeholder", BLANK () )`, then hide the placeholder column), a
  model-authoring tool or TMDL, or the Enter Data feature.
- **If created through Enter Data, it exists as a Power Query query.** In that case it is a
  loaded, final table: place the query in **Model Tables**, and still document it as a
  semantic-model organisation table.
- A measure table is optional. Measures can live on their natural fact table, organised
  with display folders. Choose one approach per model and apply it consistently.
- The leading underscore sorts it first in the field list; see `naming-conventions.md`.

## 7. Example structures

Examples use business-friendly model table names and developer-style names for unloaded
queries, as defined in `naming-conventions.md`.

### Small project (one source, about 5 queries)

```
(no query groups)
  ServerName, DatabaseName      parameters, not loaded
  Sales                         loaded
  Customer                      loaded
  Date                          loaded
```

Why: the Queries pane fits on one screen. Groups would hide four or five items behind
folders and add maintenance. Each model table reads its source in a few foldable steps, so
there is no staging layer. If the project later gains a function, give it an `fn` name even
without groups.

### Medium project (several tables, one or two sources, about 10 to 25 queries)

```
Configuration
  ServerName, DatabaseName, TimeZoneOffsetHours
Functions
  fnCleanText, fnGetFile
Staging
  stg_SalesOrders, stg_Customers, stg_Products
Transformations
  tr_SalesOrdersEnriched
Model Tables
  Sales, Customer, Product, Date
Support
  Last Refresh
```

Why: each layer has several members, so groups help. Staging reads each source object once.
Only the one query with real reshaping (`tr_SalesOrdersEnriched`) gets a transformation
layer; the others go from staging straight to the model table. Staging and transformation
queries are not loaded; Model Tables and `Last Refresh` are.

### Complex project (several sources, multiple facts, 30 or more queries)

```
Configuration
  Parameters
    ServerName, DatabaseName, RangeStart, RangeEnd
  Control Lists
    Region Mapping
Functions
  fnCleanText, fnGetFile, fnPaginateApi
Staging
  Erp
    stg_Erp_SalesOrders, stg_Erp_Customers
  Crm
    stg_Crm_Accounts
  Files
    stg_Files_Targets
Transformations
  Sales
    tr_SalesOrdersEnriched, tr_SalesTargets
  Customers
    tr_CustomerMaster
Model Tables
  Facts
    Sales, Targets
  Dimensions
    Customer, Product, Region, Date
Support
  Last Refresh, Quality Checks
```

Why: nesting keeps each group scannable. Staging is split by source system (the unit of
ownership and failure), transformations by business domain, and Model Tables by modelling
role. When a PBIX reaches this size, also consider whether shared preparation belongs in a
dataflow or a shared semantic model so other reports can reuse it.

## 8. Checklist

- [ ] Every query is classified by role using the decision order in section 3.
- [ ] Load is decided by purpose (section 5), not by folder.
- [ ] Staging and transformation queries are not loaded; Model Tables are.
- [ ] Each source object is read once; downstream queries reference, not duplicate.
- [ ] Dependencies flow one way; no orphaned or unused queries.
- [ ] Prefixes (`fn`, `stg_`, `tr_`) are used only where the layer exists; model tables have none.
- [ ] Groups are proportional to project size; no single-query groups without a reason.
- [ ] `_Measures` (if present) is documented under semantic model organisation.
- [ ] Documentation lists each query's group, role, source, and load behavior.
