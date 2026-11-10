# Analysing Existing Power BI Projects and Artifacts

Use for reviewing, explaining, troubleshooting, or improving something that already exists.
Prefer structured, editable project files over screenshots or descriptions.

Details marked **(verify)** are commonly seen but depend on tool version and export type;
confirm against the actual files before relying on them. Do not assume any single artifact
exposes the full report and semantic model.

## 1. Artifact priority

1. PBIP project folder (report + semantic model as text), TMDL, `model.bim`, PBIR report JSON.
2. PBIT template (model schema and report layout without data).
3. PBIX (binary container; limited extraction without tools).
4. Exported text: DAX measure lists, Power Query M scripts, theme JSON.
5. Screenshots or written descriptions (least reliable; say so).

When several sources disagree, trust the structured file and report the contradiction.

## 2. Formats and what they expose

### PBIP (Power BI Project)

A folder-based, text-friendly project format intended for version control. Typical contents
(verify against the actual folder):

```
<Name>.pbip                      pointer file opening the project
<Name>.Report/
    definition.pbir              report definition entry (links to the semantic model)
    definition/ (PBIR)           report.json, pages/<id>/page.json, pages/<id>/visuals/<id>/visual.json
    report.json (legacy layout)  single large JSON with pages and visuals (PBIR-Legacy)
    StaticResources/             themes, images
    .platform                    item metadata (when present)
<Name>.SemanticModel/
    definition.pbism             semantic model entry
    definition/ (TMDL)           database.tmdl, model.tmdl, relationships.tmdl, expressions.tmdl, tables/*.tmdl, cultures/
    model.bim (TMSL alternative) single JSON model definition
    .platform                    item metadata (when present)
.pbi/                            local settings and cache (typically excluded from version control)
```

Notes:
- Report format may be PBIR (many small files) or PBIR-Legacy (a single `report.json`).
  Identify which before reading.
- The `.pbi` folder can include a local cache of data. Treat it as potentially sensitive and do
  not reproduce its content.

### TMDL (Tabular Model Definition Language)

Indentation-based text for the semantic model. Objects: `table`, `column`, `measure`,
`hierarchy`, `partition`, `relationship`, `role`, `expression` (shared M/parameters),
`culture`. Properties include `dataType`, `sourceColumn`, `isHidden`, `formatString`,
`displayFolder`, `summarizeBy`, `dataCategory`, and doc comments (`///`) used as descriptions.
Illustrative fragment (syntax details: verify):

```
table Sales
    measure 'Sales Amount' = SUMX ( Sales, Sales[Quantity] * Sales[Net Unit Price] )
        formatString: #,0
        displayFolder: Sales

    column 'Customer Key'
        dataType: int64
        isHidden
        summarizeBy: none
        sourceColumn: CustomerKey

    partition Sales = m
        mode: import
        source = ...
```

### model.bim (legacy TMSL JSON)

A single JSON file with the whole semantic model: `model.tables[]` (columns, measures,
partitions with M source, hierarchies), `model.relationships[]`, `model.roles[]` (RLS filter
expressions), `model.expressions[]` (shared queries/parameters), `compatibilityLevel`,
cultures, annotations. Equivalent information to TMDL.

### PBIT (template)

A zipped template containing the model schema and report layout without data. Typically
includes a model schema JSON (UTF-16 encoded) and the report layout JSON (verify). It is
often the easiest way to analyse a PBIX-only solution without exposing data. Parameters
show their default values.

### PBIX

A zipped container, but the data model is stored in a compressed binary form that cannot be
read as text. Typically readable parts: report layout JSON and the Power Query/M source
(verify). The model (tables, measures, relationships) usually requires an external tool
that can open the file, or converting to PBIP/PBIT/TMDL. If only a PBIX is available and
no extraction capability exists, say so and ask for: a PBIP/PBIT export, the TMDL/`model.bim`,
exported measure definitions, and Power Query M scripts, only as needed.

### Theme JSON

Defines theme `name`, `dataColors`, background/foreground, semantic colors (good, neutral,
bad), `tableAccent`, text classes, and visual style defaults (verify the schema). Analyse
for consistency, contrast, and colorblind safety.

### Report definition and visual configuration

- PBIR visual JSON typically lists the visual type, the fields/measures bound to each role,
  filters, formatting objects, and interaction settings.
- PBIR-Legacy `report.json` stores each visual's configuration as an embedded JSON string
  that must be parsed to read it (verify).
- From these files you can usually reconstruct: pages, visual types, fields used, page and
  report filters, bookmarks, slicers, and drill-through/tooltip settings. You cannot
  determine rendered appearance or data values from them.

### Other metadata

Data source file (`.pbids`), deployment pipeline or Git metadata, `.platform`, gateway
or refresh settings exports. These supplement but do not replace model and report files.

## 3. Analysis procedure

1. **Inventory:** list the files provided and the project structure. State which are present
   and which are missing (for example no report definition, binary model only).
2. **Determine scope:** which report(s) and semantic model(s) are covered; whether multiple
   reports share one model (live connection) or the model is in another artifact.
3. **Reconstruct architecture:** storage mode(s), tables by role (fact, dimension, bridge,
   helper), relationships, Date table, measure tables, security roles.
4. **Analyse the model:**
   - Tables, columns (types, hidden, summarize-by, sort-by), calculated columns/tables.
   - Relationships: cardinality, direction, active/inactive, ambiguity, many-to-many.
   - Measures: grouping, folders, format strings, descriptions, dependencies.
   - Hierarchies and Date table (marked, contiguous, attributes).
   - Auto date/time (look for hidden `LocalDateTable_*` tables or the related model
     annotation) (verify).
5. **Analyse Power Query:** queries and groups (in model definitions, group information may
   be stored as query-group objects or annotations, and queries with load disabled may
   appear as shared expressions rather than tables; verify in the file), parameters, sources, transformation steps,
   staging vs final, which queries load, data types, folding risks (you cannot confirm
   actual folding from a file alone; identify likely breakers and state it as inference).
6. **Review DAX:** use `dax-standards.md` section 12. Trace measure dependencies.
7. **Analyse the report:** pages, visuals, fields bound, filters, slicers, interactions,
   drill-through, tooltips, bookmarks, navigation, theme.
8. **Check naming:** apply `naming-conventions.md`; report existing -> recommended names.
9. **Identify issues:** performance, modelling, usability, maintainability, security.
10. **Recommend improvements** based on what the files actually show.

## 4. What files can and cannot tell you

| Question | Answerable from files? |
|---|---|
| Table/column/measure/relationship definitions | Yes (TMDL, model.bim, PBIT) |
| DAX and M source code | Yes |
| Which fields a visual uses, filters, interactions | Yes (report JSON) |
| Actual data values, row counts | No (unless data is embedded; do not infer) |
| Whether a query actually folds | Not reliably; needs the editor/diagnostics |
| Real refresh duration, memory use, query timings | No; needs Service history, Performance Analyzer, DAX Studio |
| RLS role membership | No; membership is configured in the Service |
| Whether a gateway/credential works | No |
| Report appearance and layout quality | Partly (positions and sizes); visual inspection needs a render |
| Business meaning of a measure | Only as inferred from names/logic; confirm with the business |

State inference as inference. Ask for runtime evidence (screenshots of errors, refresh
history, Performance Analyzer output, sample data) only when necessary.

## 5. Typical findings checklist

Model:
- Bidirectional or many-to-many relationships without justification.
- Missing, unmarked, or non-contiguous Date table; Auto date/time enabled.
- Snowflaked or mixed-grain tables; wide denormalised fact tables.
- Visible key columns; missing hidden flags, summarize-by None, sort-by.
- Calculated columns that could be Power Query or measures.
- Implicit measures in use where governed measures are intended.
- Measures with no format string, description, or display folder.
- Unused columns/tables (cross-check against report field usage).
- DirectQuery on large tables without aggregations; mixed storage modes with limited
  relationships.

Power Query:
- Hardcoded paths, servers, credentials, or dates; missing parameters.
- Duplicate source reads; no staging; steps that break folding early.
- Query organisation (see `power-query-organisation.md`): no groups in a large project, or
  single-query groups in a small one; staging or transformation queries that are loaded;
  final tables with layer prefixes; queries in a group that does not match their role;
  orphaned queries; duplicated (not referenced) source queries; load decided by habit.
  Judge load and role from what the query does, not from its folder.
- Unnecessary type changes or sorting; loading columns that are never used.
- Silent error handling that drops rows.

DAX:
- `/` instead of `DIVIDE`, unnecessary `IFERROR`, `FILTER` over whole tables, repeated
  expressions, hardcoded literals, duplicated business logic.

Report:
- Overloaded pages, unsuitable chart types, inconsistent formatting or theme, missing titles
  or alt text, unrestricted interactions, color-only status.

Security and governance:
- RLS defined but unclear testing; sensitive columns without OLS where needed (verify).
- Secrets or personal data embedded in files or queries.

## 6. Reporting

Separate clearly:

| Category | Meaning |
|---|---|
| Existing implementation | What the files define |
| Observed behavior | What can be seen or was demonstrated (for example a run, an error, a screenshot) |
| Identified problems | Defects or deviations from the standards, with evidence |
| Potential risks | Things that may fail or mislead under some conditions |
| Recommended improvements | Suggested changes and why |
| Proposed implementation changes | Concrete edits, marked as not applied |

Suggested report outline (scale to the request; short questions get short answers):
1. Scope and inputs (artifacts, limitations).
2. Architecture overview.
3. Semantic model analysis.
4. Power Query analysis.
5. DAX analysis.
6. Report pages and visuals.
7. Naming compliance (counts and a table of existing -> recommended).
8. Findings (severity, evidence, confirmed vs inferred).
9. Recommendations (prioritised, none applied).

## 7. Rules for handling files

- Treat the user's files as read-only. Do not edit, regenerate, or "fix" project files unless
  explicitly asked to implement changes; then say which files change, and recommend working
  on a copy under version control.
- Do not reveal credentials, connection strings with secrets, access tokens, tenant
  identifiers, or personal data. Describe such items by location and role, and flag
  them as findings.
- Real names, emails, and company data in embedded data, RLS filters, or comments are
  sensitive; describe the structure instead of copying values unless needed.
- Do not invent properties, relationships, DAX, or logic that is not in the artifacts. If
  an artifact is binary, incomplete, or inaccessible, state the limitation and request an
  alternative export only if needed to answer.
