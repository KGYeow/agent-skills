# Business Requirements and KPI Analysis

Understand the business need before proposing any technical design. A report that answers
the wrong question is wrong regardless of how well it is built.

## 1. Discovery questions

Ask only what is missing, in one batch, and group them. Skip questions the user already answered.

**Purpose and decisions**
- What business problem or decision does this report support?
- Who acts on it, and what action follows from what they see?
- What does the current process look like (spreadsheet, system report) and what is wrong with it?

**Audience and usage**
- Who are the audiences (executives, managers, analysts, operational staff)?
- How will it be used: scheduled review, daily operations, self-service exploration?
- Device and delivery: desktop, mobile, embedded, email subscription, printed/exported?

**Metrics**
- Which KPIs and measures are required? How is each defined (see section 2)?
- Are there targets, budgets, or thresholds? Who owns them and where do they live?

**Dimensions and detail**
- By what do users slice (time, geography, product, organisation, customer)?
- Required drill-down paths and the lowest level of detail needed.

**Time**
- Reporting periods (day, week, month, fiscal calendar)? Fiscal year start?
- Comparisons required (prior period, prior year, target, rolling windows)?
- Data latency: how fresh must the data be? Is the current partial period shown?

**Data**
- Source systems, owners, access method, expected volume and growth.
- Known data-quality issues; history required; time zone of timestamps.

**Security and governance**
- Who may see what (row-level or object-level restrictions)? Sensitivity of the data?

Do not ask about things you can decide with a sensible default; state the default instead
and let the user correct it.

## 2. KPI definition

Never assume a KPI is obvious from its name. "Revenue", "Active Customer", "Churn", "On-Time
Delivery", and "Utilisation" each have several legitimate definitions. Resolve the definition
before writing DAX.

Capture each KPI in a specification:

| Field | Description |
|---|---|
| Name | Business name, as users will see it |
| Business definition | One or two plain sentences |
| Formula | Numerator / denominator or calculation logic in words |
| Numerator | What is counted/summed, including filters and exclusions |
| Denominator | What it is divided by, including filters (for ratios) |
| Aggregation behavior | Additive, semi-additive (for example balances over time), or non-additive (ratios, distinct counts) |
| Grain | The row-level grain the calculation starts from |
| Time basis | Which date drives it (order date, ship date, posting date, snapshot date) |
| Periods and comparisons | YTD, MTD, rolling 12 months, prior year, vs target |
| Dimensions | Which attributes it can be sliced by; any that must not apply |
| Edge cases | Zero or blank denominator, negative values, returns/credits, nulls, partial periods, late-arriving data |
| Unit and format | Currency, percent, count; decimals; scale (K/M) |
| Targets / thresholds | Values and how good/neutral/bad are decided |
| Source | System/table and owner |
| Validation reference | Independent number or query the result must match |

### Edge-case prompts

- What should the KPI show when there is no data: blank, zero, or "N/A"?
- Are cancelled, returned, test, or internal records excluded?
- Is the current, incomplete period compared like-for-like with the prior period?
- What happens with duplicates, backdated corrections, or restated history?
- Are currency conversions required, and at which rate (transaction, month-end, fixed)?
- Is a distinct count per period summed across periods (it must not be)?

### Example (generic)

| Field | Value |
|---|---|
| Name | On-Time Delivery % |
| Business definition | Share of delivered orders that arrived on or before the promised date. |
| Numerator | Count of delivered orders where delivery date <= promised date. |
| Denominator | Count of all delivered orders in the period (excludes cancelled and not yet delivered). |
| Aggregation | Non-additive (ratio). Never sum or average the percentage across groups. |
| Time basis | Delivery date |
| Comparisons | Prior month, target of a stated percentage supplied by the business |
| Edge cases | No deliveries in period -> blank. Orders with no promised date -> excluded and counted in a data-quality note. |
| Format | Percentage, one decimal |

## 3. Translating requirements into a technical specification

Produce, in this order:

1. **Grain and fact tables:** what one row represents for each fact.
2. **Dimensions:** attributes needed for slicing and hierarchies.
3. **Measures:** each KPI mapped to named measures (base, then time-intelligence variants).
4. **Report pages:** one purpose per page, the questions it answers, visuals per question.
5. **Interactions:** filters, slicers, drill-through, tooltips.
6. **Data requirements:** sources, refresh cadence, history, security rules.
7. **Open questions and assumptions:** explicitly listed.

Requirement-to-design mapping:

| Business statement | Technical consequence |
|---|---|
| "Compare with last year" | Date table required; prior-year measure; like-for-like partial-period decision |
| "By region and product" | Region and Product dimensions related to the fact |
| "Who can see what" | RLS design; security mapping table; roles; testing plan |
| "Daily refresh by 7 AM" | Refresh schedule, gateway availability, source cut-off times |
| "Drill from summary to transaction" | Drill-through page or table visual at fact grain; check row volume |
| "Real-time" | Clarify the actual latency; consider DirectQuery or streaming; weigh performance |
| "Executive overview" | Few KPIs, strong hierarchy, minimal interaction |

## 4. Prioritisation and scope

- Separate must-have KPIs from nice-to-have; deliver the core first.
- Prefer fewer, well-defined KPIs over many loosely defined ones.
- Record decisions and assumptions so they can be confirmed with stakeholders.
- Do not over-engineer: if a requirement can be met by a simple measure and standard visual,
  do not build calculation groups, field parameters, or composite models.
