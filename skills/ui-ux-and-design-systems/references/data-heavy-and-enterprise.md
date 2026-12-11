# Data-Heavy and Enterprise Application Design

Business applications often optimise for efficiency, clarity and operational usability over
decoration. Do not assume enterprise software should look like a minimalist consumer product.
Balance density and readability; let user expertise and frequency of use guide the choice.

## Information density
- Offer a sensible default density and, where users vary, a density toggle (compact / comfortable).
- Dense does not mean cramped: maintain row separation, alignment, consistent column rhythm, and legible type.
- Use hierarchy (weight, colour, grouping) so important values stand out within dense content.
- Reduce noise: avoid redundant labels, decorative borders and unneeded icons; use whitespace for grouping.

## Data tables and grids
**Choose a table when users compare attributes across records; choose cards/lists for browsing or heterogeneous content.**
- **Columns:** order by importance and workflow; identifier/name first; right-align numbers (with consistent decimals and units), left-align text, align dates; header labels short and unambiguous; units in header.
- **Sorting:** clear indicator and default sort; multi-column sort only for expert needs; stable sort.
- **Filtering and search:** global search plus column/faceted filters; show active filters as removable chips; "Clear all"; persist or save views; show result counts; support quick filters for common cases.
- **Pagination vs infinite scroll vs virtualised scroll:** pagination for goal-directed work with totals and stable positions (default for enterprise); virtual scrolling for very large sets where scanning matters; avoid infinite scroll for tasks needing footers or specific records. Allow page size selection.
- **Column management:** show/hide, reorder, resize, pin/freeze first column and header; reset to default; save per user.
- **Row selection:** checkbox column; select-all semantics clear (this page vs all matching); selection count; persistent across pages when feasible.
- **Row actions:** primary action by clicking the identifier or row; secondary actions in an overflow menu; avoid many icon buttons per row.
- **Inline editing:** use for quick, low-risk changes of simple fields; clear edit affordance, immediate validation, explicit save/cancel or auto-save with feedback; complex or dependent edits belong in a detail view/drawer. Keyboard navigation between cells (Tab/Enter/Esc) is expected in heavy data entry.
- **Grouping and summaries:** group by key attributes with collapsible group headers and subtotals; totals row (sticky) for numeric columns; make scope of totals clear (filtered vs all).
- **Status:** status chip with text label (plus colour/icon); limited, well-defined status set.
- **Long text:** truncate with tooltip or expand; wrapping for important columns; do not hide key values.
- **Row states:** hover, selected, focused, expanded, error, loading, disabled; highlight newly changed rows.
- **Export:** clear format options (CSV, Excel, PDF), scope (current view / all / selected), indication of large exports and progress, respect permissions.
- **Empty / no results / error:** designed states inside the table frame (see `interaction-and-states.md`).
- **Loading:** skeleton rows; keep headers; maintain scroll position on refresh.
- **Small screens:** see `responsive-and-accessible-design.md`.

## Search and filter design
- Prefer one obvious search box plus structured filters. Provide operators (contains, equals, range, in) only when users need them.
- Complex querying: advanced search / query builder with readable summary, saved filters, and shareable URLs.
- Instant filtering for cheap queries; explicit "Apply" for expensive or multi-step filters.
- Show what is applied and how to remove it. Explain no-results cases.

## Bulk operations
- Selection mechanics, a bulk action toolbar that appears with selection, showing the number selected.
- Confirm destructive or irreversible bulk actions with counts and scope; allow undo or provide a processing report (succeeded, failed with reasons).
- Process long bulk tasks asynchronously with progress and notification.

## Detail and master-detail
- Detail header: identity, status, key facts, primary actions.
- Organise details into sections or tabs by user task, not by database table; keep frequently used information visible without extra clicks.
- Master-detail with split pane or drawer enables quick sequential review while keeping list context; provide next/previous record navigation.
- Related records: summarised lists with links; count badges; avoid deep nested navigation.
- Distinguish read, edit and locked states; show last modified and by whom.

## Forms at scale
- Group fields logically with headings; use sections, side navigation or tabs for very long forms; stepper only for truly sequential tasks.
- Use multi-column layouts for short related fields on wide screens; maintain predictable tab order.
- Smart defaults, copy-from-previous, lookups with search, remembered values, keyboard-friendly inputs, and inline validation.
- Dependent fields: reveal conditionally with clear logic; avoid layout jumps.
- Draft saving and unsaved-change warnings; field-level help; required markers; validation summaries with jump links.
- Line-item editors (grids within forms): add/remove rows, totals, keyboard entry.

## Navigation for complex applications
Shell patterns and their trade-offs: see `layout-architecture-and-shell-patterns.md`.
- Persistent, predictable global navigation (sidebar or top bar) grouped by domain/module; limit depth (2-3 levels); show current location and breadcrumbs.
- Search / command access for large feature sets; favourites and recents for frequent items.
- Role-based visibility: hide irrelevant modules; clearly explain unavailable actions when users expect them.
- Multi-entity context (company, branch, period): visible, changeable, and clearly affecting displayed data.

## Workflow, status and audit
- Workflow tracker showing stages, current stage, owner, due dates, and outcomes; actions available at each stage explicit.
- Approval decisions with context, required comment on reject/return, delegation/reassignment, and a history of decisions.
- Audit history: who, what changed (before/after), when; filterable; chronological; read-only.
- Notifications and tasks: central inbox of items needing action, prioritised; avoid notification overload.

## Dashboards and analytics in business apps
- Lead with the decisions the dashboard supports; show KPIs with comparison (previous period, target) and units, followed by trends, breakdowns, and exceptions.
- Limit the number of widgets; group by theme; consistent date/filter controls that clearly apply to all or specific widgets.
- Choose chart types for the data question (see `component-selection.md`); label directly; provide drill-down to underlying records preserving filters; show data freshness; table alternative for accessibility.
- Avoid chartjunk, 3D, truncated axes that mislead, and colour-only encoding.

## Performance perception
Show immediate feedback, skeletons, incremental loading, and avoid blocking the whole page for one slow widget. Technical optimisation belongs to `frontend-development`.

## Quality heuristics for enterprise UIs
Task completed with minimal clicks? Common actions visible? Keyboard-efficient? Predictable? Consistent terminology with the domain? Safe for destructive actions? Scales to 10x more data? Readable at the chosen density? Role-appropriate?
