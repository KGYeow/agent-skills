# Report Design, Visualization, and UI/UX

Design for the audience and the decision. Every element should earn its place.

## 1. Layout and page organisation

- One purpose per page; name the page after the question it answers.
- Typical flow: summary KPIs at the top, trends and comparisons in the middle, detail
  (tables, matrices) at the bottom. Reading order follows top-left to bottom-right.
- Use a consistent grid and alignment; keep identical positions for repeated elements
  (title, filters, navigation) across pages.
- Limit visuals per page. There is no fixed limit, but each visual issues queries; keep pages
  focused and test render time. Move secondary detail to drill-through or tooltip pages.
- Use the standard 16:9 canvas unless the delivery channel requires another. Plan a mobile
  layout only if mobile use is a requirement.
- Keep a navigation pattern (page navigator or buttons) in the same place on every page.
- Provide an About / Guide page when definitions, data refresh time, or interpretation notes
  matter to the audience. Show data freshness (last refresh) on the report.

## 2. Visual hierarchy

- The eye should land first on the most important number or message.
- Use size, position, and contrast to rank importance; avoid giving every element equal weight.
- Group related visuals; separate groups with whitespace rather than borders.
- Limit text to what helps interpretation; remove decoration that carries no data.

## 3. Choosing a visual

The tool-independent chart guidance (choice by question, volume limits, accessible alternatives) lives in the
`ui-ux-and-design-systems` skill, `references/charts-and-data-visualisation.md`; use it when available. The table
below maps those choices to Power BI visuals.

| Analytical purpose | Suitable visuals | Avoid |
|---|---|---|
| Single headline value | Card, KPI visual (with target/trend) | Gauge unless a target/range matters |
| Compare categories | Bar/column (sorted) | Pie with many categories |
| Trend over time | Line, area (single series), column for discrete periods | Stacked area with many series |
| Part-to-whole | Stacked bar, 100% stacked bar, treemap; pie/donut only with very few slices | Pie with more than a few slices |
| Ranking | Sorted bar (top N) | Unsorted charts |
| Distribution | Histogram-style column, box/violin via suitable visual | Averages alone |
| Relationship between two measures | Scatter / bubble | Dual-axis lines implying correlation |
| Variance / bridge | Waterfall | Stacked columns for contributions to change |
| Geography | Map / filled map only when location matters | Maps for a few categories a bar could show |
| Detail and exact values | Table | A table when a chart tells the story faster |
| Cross-tab | Matrix (with subtotals as needed) | Matrix with excessive columns |
| Progress to target | Bullet-style, KPI visual, bar with target line | 3D or decorative gauges |

Principles:
- Bar and column charts start at zero. Truncated axes on bars mislead.
- Avoid 3D effects, shadows, and decorative backgrounds.
- Avoid dual axes unless the relationship is explained; they are easy to misread.
- Limit series and categories; group the tail into "Other" when needed.
- Sort deliberately (by value for ranking, by time for trends, logical order for stages).
- Label directly where possible; avoid legends that force lookups.
- Use consistent number formats, units, and decimals across the report.
- Custom visuals: check certification, maintenance, performance, and accessibility before
  using; prefer built-in visuals.

## 4. KPI cards, tables, and matrices

- KPI cards: show the metric name, the value, and context (comparison, trend, target). A
  bare number without context is hard to interpret.
- Tables: show only needed columns, sensible order, aligned numbers, conditional formatting
  for exceptions, and a default sort. Avoid tables with hundreds of rows as the main view;
  use them for drill-through detail.
- Matrices: use for hierarchies and cross-tabs; define default expansion; check subtotal
  behaviour against the measure definitions.

## 5. Slicers, filters, drill-through, tooltips, bookmarks

- **Slicers:** use few, meaningful slicers; put them in a consistent place; show current
  selection clearly. Use hierarchical or dropdown styles to save space. Sync slicers across
  pages only where users expect persistence. Consider "Apply" buttons or query reduction
  settings for large models.
- **Filters pane:** use visual, page, and report-level filters for fixed scope; hide or
  lock filters that users should not change.
- **Drill-through:** hidden pages receiving a filter context (for example Customer Detail);
  include a back button and the same title that shows the selected entity.
- **Tooltips:** report-page tooltips for supporting context; keep them small and fast.
- **Bookmarks:** use for view toggles, reset-filters, and navigation states. They can be
  fragile when fields change and can cause maintenance overhead; prefer field parameters
  or native features when they meet the need. Name them per `naming-conventions.md`.
- **Navigation:** page navigator or buttons with consistent labels; hide utility pages.

## 6. Conditional formatting and dynamic titles

- Use conditional formatting to highlight exceptions (colors, icons, data bars), driven by
  rules or by a measure that returns a color/state. Keep rules simple and consistent.
- Do not use red/green alone to communicate status (see accessibility).
- Dynamic titles and subtitles: drive from a DAX measure so they reflect the active
  filters (see `dax-standards.md`). Test the "no selection" and "multiple selection" cases.
- Add a visible legend or note explaining the meaning of conditional colors.

## 7. Cross-filtering and interactions

- Define intended interactions: which visuals filter, highlight, or ignore others. Turn off
  interactions that cause confusion or excess queries (Edit interactions).
- Cross-highlight versus cross-filter: know which behaviour a visual uses and test totals.
- Avoid unrestricted interactions across every visual on busy pages; each interaction
  triggers queries.

## 8. Responsive layout

- Design for the smallest expected screen first; check at a typical laptop resolution.
- Use mobile layout view only if mobile access is required; prioritise KPIs and key
  visuals there.
- Check "fit to page" / "fit to width" behaviour and ensure text remains legible.

## 9. Accessibility

Aim for broad usability. Full WCAG validation requires manual testing with assistive
technologies and expert review; do not claim compliance from checks alone.

- Provide alt text for visuals and meaningful titles.
- Set a logical tab order and reading order; keyboard navigation must reach all controls.
- Meet contrast guidelines (for text commonly 4.5:1 against its background; larger text and
  graphical elements have lower thresholds; verify the current guideline).
- Never rely on color alone: add icons, labels, patterns, or markers.
- Use colorblind-safe palettes; test with a simulator.
- Use readable font sizes; avoid tiny labels.
- Avoid flashing or auto-moving content.
- Provide a data table alternative where a chart is dense (Show as table / "Show data").
- Set the report language correctly.
- Use clear, plain-language labels and avoid jargon.

## 10. Data storytelling

- Lead with the message: the title or subtitle states what to notice when the data supports it.
- Provide context: comparison to target, prior period, or benchmark.
- Reveal detail progressively: summary first, drill-through for detail.
- Keep an order that supports a narrative (overview -> drivers -> detail -> actions).
- Annotate unusual events if the audience needs them to interpret the data.
- Avoid misleading techniques: cherry-picked ranges, inconsistent scales between related
  charts, hidden filters affecting totals (state active filters visibly).

## 11. UI/UX visual standards

**Typography**
- Use a small, consistent set of font sizes and weights: page title, section header, visual
  title, body, label. Common starting ranges: page title about 20-24 pt, visual title 12-14 pt,
  labels and axes 10-12 pt (guidelines, not rules).
- Use one or two typefaces. Prefer widely available fonts so output is consistent for all users.
- Left-align text; avoid ALL CAPS for long strings.

**Color**
- Use a restrained palette: one neutral base, one primary accent, and semantic colors for
  status. Limit simultaneous categorical colors.
- Semantic colors: good, neutral, bad, and a highlight color; keep them consistent
  across the report.
- Use sequential palettes for ordered magnitude, diverging for above/below a midpoint,
  categorical for unordered groups.
- Check contrast and colorblind safety.

**Spacing and alignment**
- Use a consistent gutter between visuals and consistent padding inside them.
- Align edges and baselines; align related visuals to a grid.
- Whitespace is a design element; do not fill every gap.

**Consistency**
- Reuse the same title style, border/shadow settings, and background across visuals.
- Maintain the same slicer style, button style, and icon set throughout.
- Prefer a theme file over formatting each visual manually.

**Interaction patterns**
- Visible affordances for clickable elements; consistent hover/selected states.
- Provide reset and back controls where users could get lost.

## 12. Themes and project branding

- Keep generic design principles (this file) separate from project branding.
- Do not hardcode any organisation's colors, fonts, or logos in the global skill.
- When the project has branding guidelines, ask for them (corporate colors, fonts, logo
  usage, existing templates), and capture them in a theme JSON file stored with the
  project.
- If no branding is supplied, propose a neutral theme and label it as a placeholder.
- A theme JSON centralises data colors, text classes, and visual defaults; validate by
  importing it in Power BI Desktop.

Illustrative neutral theme (placeholder only, not a brand):

```json
{
  "name": "Neutral Analytics",
  "dataColors": ["#1F4E79", "#2E86AB", "#F18F01", "#C73E1D", "#6C757D", "#A3B18A"],
  "background": "#FFFFFF",
  "foreground": "#252423",
  "tableAccent": "#1F4E79",
  "good": "#2E7D32",
  "neutral": "#F9A825",
  "bad": "#C62828"
}
```

Verify theme property names against the current Power BI theme schema before relying on them.

## 13. Report design review checklist

- [ ] Each page has one clear purpose and a name that reflects it.
- [ ] Most important message is visible first.
- [ ] Visual types fit the analytical purpose; no misleading scales or 3D.
- [ ] Titles are descriptive; units and periods are clear; data freshness is visible.
- [ ] Interactions are intentional; unnecessary cross-filtering is off.
- [ ] Colors are consistent, semantic, and not the only carrier of meaning.
- [ ] Alt text, tab order, and contrast reviewed.
- [ ] Layout is aligned and consistent across pages; theme applied from a file.
- [ ] Performance of the slowest page is acceptable (see `performance-and-validation.md`).
