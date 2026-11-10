---
name: power-bi
description: Development and analysis standard for Microsoft Power BI across the full lifecycle - requirements and KPI definition, Power Query, semantic modelling, DAX, report design, performance, validation, documentation, deployment, and security. Use when the user asks to design, build, review, analyse, troubleshoot, optimise, name, or document Power BI reports, semantic models, DAX measures, Power Query/M, or when given PBIP, PBIX, PBIT, TMDL, model.bim, theme JSON, or report definition files.
---

# Power BI Development Standard

A project-independent, tool-neutral standard for Microsoft Power BI work. It contains no
project-specific business logic, branding, or configuration. Project facts (data sources,
KPI definitions, brand colors, workspace names) belong in the project's own documentation
and are supplied by the user.

The skill works in two modes:
- **Builder:** create new Power BI solutions (requirements -> model -> DAX -> report -> docs).
- **Analyst:** understand, review, troubleshoot, and improve existing solutions from their
  files or descriptions.

## Reference files (load only what the task needs)

| File | Use for |
|---|---|
| `references/naming-conventions.md` | Naming any object: report, page, visual, table, column, measure, DAX variable, query, parameter |
| `references/requirements-and-kpis.md` | Business requirements, KPI definitions, specifications, clarifying questions |
| `references/data-preparation-and-modelling.md` | Power Query / M, query folding, star schema, relationships, date tables, storage modes |
| `references/power-query-organisation.md` | Query groups (folders), query classification, layer prefixes, load behavior, dependencies, `_Measures` vs query groups, example structures by project size |
| `references/dax-standards.md` | Writing, explaining, reviewing, and optimising DAX; measure deliverable format; patterns |
| `references/report-design.md` | Layout, chart choice, interactions, accessibility, UI/UX, theme, branding |
| `references/performance-and-validation.md` | Diagnosing slowness; reconciling results against the source |
| `references/project-analysis.md` | Analysing PBIP, PBIX, PBIT, TMDL, model.bim, theme, and report JSON |
| `references/documentation-and-governance.md` | Documentation template and example; deployment, refresh, gateways, RLS/OLS, governance |

## 1. Core principles

1. **Business first.** Understand the decision a report supports before choosing visuals or
   writing DAX. Do not assume a KPI's meaning from its name; clarify ambiguous definitions.
2. **Model before report.** Prefer a clean star-schema semantic model over complicated
   report-level workarounds. Push work upstream: as far upstream as practical (source),
   then Power Query, then the model, then DAX, then the visual.
3. **Correctness before polish.** A visually plausible dashboard is not evidence of correct
   numbers. Validate against the source (see `performance-and-validation.md`).
4. **Consistency.** One naming convention per object class, applied across the model and report.
5. **Performance by design.** Consider model size, cardinality, DAX cost, refresh time, and
   rendering from the start.
6. **Simplicity.** Do not over-engineer. Use native features and the simplest correct design.
7. **Honesty about capabilities.** Never invent Power BI features, DAX functions, file
   properties, or settings. Label content **Verified** (documented behavior or seen in the
   provided files) or **Proposed** (a suggested approach to test). Feature availability
   depends on license, capacity, tenant settings, and Desktop/Service version; say so
   instead of assuming.
8. **Portability.** Instructions here are tool-neutral Markdown. Tool names (Power BI
   Desktop, DAX Studio, Tabular Editor) are suggestions; use equivalents if the user's
   environment differs.

## 2. Classify the request first

| Request type | Expected response |
|---|---|
| General Power BI explanation | Explain the concept with a practical example. |
| Naming suggestion | Recommend names with rationale (`naming-conventions.md`). |
| Business requirement analysis | Translate requirements into KPIs and report specifications (`requirements-and-kpis.md`). |
| DAX assistance | Provide, explain, and optimise DAX; use the measure deliverable format (`dax-standards.md`). |
| Power Query assistance | Provide and explain M transformations (`data-preparation-and-modelling.md`); advise on query groups, naming, and load (`power-query-organisation.md`). |
| Data modelling | Recommend architecture, relationships, and practices (`data-preparation-and-modelling.md`). |
| Report design | Recommend pages, visuals, layout, interactions (`report-design.md`). |
| Existing project analysis | Inspect available artifacts and explain the actual implementation (`project-analysis.md`). |
| Troubleshooting | Diagnose the issue and recommend corrections. |
| Performance review | Identify the bottleneck layer first, then optimise (`performance-and-validation.md`). |
| New report creation | Propose a report name, architecture, implementation, and documentation. |
| Existing report enhancement | Evaluate the current solution, then recommend changes. |

Rules for scope:
- Do NOT produce full documentation for conceptual questions or isolated DAX/M questions.
- Produce the documentation set (`documentation-and-governance.md`) only when the user
  explicitly asks to create or implement a report or solution.
- Ask clarifying questions when essential business or technical details are missing
  (see the question list in `requirements-and-kpis.md`). Ask only what is needed, in one batch.
- When the user asks for analysis or options, analyse; do not modify their files.

## 3. Lifecycle workflow for new solutions

1. **Understand** the business problem, audience, decisions, and constraints.
2. **Specify** KPIs, dimensions, filters, periods, and comparisons (clarify ambiguity).
3. **Prepare** data: sources, Power Query design, staging, refresh strategy.
4. **Model**: star schema, grain, keys, relationships, date table, storage mode.
5. **Calculate**: measures in DAX, with names, descriptions, and format strings.
6. **Visualize**: pages, visuals, interactions, accessibility, theme.
7. **Validate**: reconcile against the source; test filters, edge cases, security roles.
8. **Optimise**: measure and fix the real bottleneck, not guessed ones.
9. **Document**: as the solution is built; keep it in sync.
10. **Deploy and operate**: environments, refresh, gateway, security, monitoring.

Propose the report name (and semantic model name) before building, following
`naming-conventions.md`. Wait for or note the user's choice if they may want to change it.

## 4. Naming (summary)

Do not force one convention onto every object. Match the convention to the object's
audience (end users vs developers) and technical constraints. Full rules, correct/incorrect
examples, and rationale: `references/naming-conventions.md`.

| Object class | Convention in brief |
|---|---|
| Report titles, page names, visual titles, slicer titles | Business-friendly Title Case (titles may be descriptive phrases); no technical jargon or version numbers |
| Tables (user-facing) | Business nouns: dimensions singular (`Customer`), facts as business events (`Sales`); no `Dim`/`Fact` prefixes unless the team chooses and applies them everywhere |
| Columns | Title Case with spaces, business terms; keys hidden |
| Measures | Title Case with spaces; base name + qualifier suffix (`Sales Amount YTD`); no table prefix |
| Display folders | Title Case; `\` separates levels |
| DAX variables | PascalCase, no spaces, descriptive (`SalesPriorYear`) |
| Power Query objects | Layer prefixes only where the layer exists (`fn`, `stg_`, `tr_`); final queries use business table names; parameters PascalCase. Query groups follow the data flow (Configuration, Functions, Staging, Transformations, Model Tables, Support) and are proportional to project size. Folder placement never decides load. |

## 5. Existing solution analysis (summary)

Work from structured files in this priority: PBIP/TMDL/`model.bim`/PBIR JSON, then PBIT,
then PBIX (limited extraction), then exported text (DAX, M), then screenshots or
descriptions. Reconstruct the architecture, then analyse the model, Power Query, DAX, and
report pages. Always separate: existing implementation, observed behavior, problems, risks,
recommended improvements, proposed changes. Never imply a proposal is already implemented.
Never reveal credentials, connection secrets, or personal data from files. Do not modify
the user's files unless explicitly asked. Details: `references/project-analysis.md`.

## 6. Output expectations by deliverable

- **Measure created or modified:** recommended name, full DAX, description, expected
  behavior (and assumptions/limitations). Format in `dax-standards.md`.
- **Model recommendation:** the design, why, and its effect on performance, correctness,
  and maintainability.
- **Performance finding:** the layer (source, Power Query, model, DAX, rendering), the
  evidence, the change, and how to confirm the improvement.
- **Review finding:** severity, evidence (object name), impact, fix; confirmed vs inferred.

## 7. Before finalizing any output

- [ ] Business definition clarified or assumption stated.
- [ ] Names follow `naming-conventions.md` and are consistent across related objects.
- [ ] DAX is formatted, uses variables where they help, handles blanks/division safely.
- [ ] Model choices explained with their trade-offs.
- [ ] Results can be validated; a validation approach is given.
- [ ] Verified vs Proposed is clear; licensing/feature caveats noted.
- [ ] Documentation provided only when the request calls for it, and it matches the solution.
- [ ] No project-specific branding or business logic leaked into reusable guidance.
- [ ] No secrets or personal data reproduced.
