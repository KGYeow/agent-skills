# Charts and Data Visualisation

Load this file when choosing, designing or reviewing a chart, a dashboard visual or a KPI display.
Guidance is tool-independent: map each choice to the project's charting library or BI tool.

## Start from the question, not the chart
1. Name the question the reader must answer ("Are we on target?", "Which site is worst?").
2. Decide whether a chart is needed at all. One number with context is a KPI card; exact values
   to look up or compare row by row are a table.
3. Pick the chart from the table below, then check volume, encoding and the accessible alternative.

## Chart choice by question

| Question | Best choice | Do not use it when | Volume guide | Encoding beyond colour | Accessible alternative |
|---|---|---|---|---|---|
| How does a value change over time? | Line; columns for a few discrete periods | Fewer than about 4 points (use a KPI card with delta); more than 5-6 series (use small multiples or let users pick series) | Aggregate to a coarser period when points outnumber the pixels available | Line style (solid, dashed, dotted) and a label at the end of each line | Period-by-period table plus a one-sentence trend summary |
| How do categories compare? | Bar, sorted by value unless categories have a natural order | The data is over time (use line); the point is share of a whole | Vertical bars up to about 12 short labels; horizontal bars for long labels or up to about 30; beyond that a sortable, searchable table | Value labels on or beside bars | Sortable table plus a summary naming the highest and lowest |
| What ranks highest or lowest? | Horizontal bar, sorted, top N with the rest grouped as "Other" | Order does not matter to the reader | Show 5-15 items; let users expand | Rank number or value label per bar | Ranked table |
| What share does each part take? | 100% stacked bar or a single labelled bar; pie or donut only for 2-5 clearly different parts | More than 5 parts; parts differ by only a few percent; exact values matter | Group small parts into "Other" so at most 5-6 remain | Percentage and name printed on or next to each segment; patterns or separators between segments | Table of parts with values and percentages |
| Are we on target? | KPI card with target and delta for one measure; bullet chart (bar with target marker) for several | No target or threshold exists | Bullet charts suit a grid of about 3-10 measures; a gauge only for a single measure with defined bands | Actual, target and a status word ("Below target") as text; labelled threshold bands | The same text in a one-row table |
| How are values spread? | Histogram; box plot to compare groups for a data-literate audience | Fewer than about 20 values per group (show the values instead) | Any volume, since values are binned | Median, quartiles and outliers labelled | Summary statistics table (count, min, median, max, quartiles) |
| What made the total change? | Waterfall (bridge) | Changes are not additive; the reader only needs the final total | About 4-12 steps; group minor steps into "Other" | Signed values and up/down markers, not red and green alone | Running-total table with each step's change |
| Where do items drop out of a process? | Funnel or horizontal bars in stage order | Stages are not sequential; fewer than 3 stages | About 3-8 stages; group minor steps | Stage name, count and conversion percentage visible on each stage | Stage table with counts and step-to-step conversion |
| Do two measures move together? | Scatter plot | Either variable is categorical (use grouped bars); fewer than about 20 points | For hundreds of points use transparency; for thousands, bin or aggregate | Marker shape per group plus direct group labels | Data table plus a sentence describing the relationship, without implying cause |
| How does the mix change over time? | Stacked columns, or stacked area with few series | More than 4-5 series; the reader must compare individual series precisely (use small multiples or lines) | Keep series order identical across periods | Consistent series order, separators and direct labels | Table of periods by series |
| Where are the hot spots across two dimensions? | Heatmap (for example day by hour, line by defect type) | Fewer than about 20 cells (use bars); the reader needs exact values everywhere | Aggregate when cells become too small to read or target | Value or symbol printed in each cell; a labelled scale | Grid table with the same rows and columns |
| How does a total break down through levels? | Tree table with expandable rows as the primary view; treemap only as a supplement | More than 2-3 levels in a treemap; siblings must be compared precisely | Filter to the top items when nodes become too small to label | Labels and borders on every block | Tree table or indented list |

Avoid in business applications: 3D charts, word clouds, radar charts for precise comparison, and
decorative gauges. Use dual axes only with clear labelling and a stated reason.

## Rules for every chart
- **Title states the question or the answer**, with units and period ("Scrap rate by line, last 30 days, %").
- **Bars start at zero.** A line may use a narrower axis range when the change is the point; label the axis.
- **Label directly** where possible; a legend forces the eye to look up colours.
- **Sort deliberately:** by value for comparison and ranking, by time for trends, by process order for stages.
- **Colour has a job:** one accent for the item that matters, neutral for the rest, semantic colours
  (good, warning, bad) only for status, and the same meaning everywhere in the product.
- **Never rely on colour alone:** pair it with text, shape, pattern, position or line style (WCAG 1.4.1).
  Non-text chart elements need at least 3:1 contrast against adjacent colours (WCAG 1.4.11).
- **Show context:** comparison period, target, or benchmark, so a number can be judged.
- **Empty, loading and error states** apply to charts too; a blank chart area is not an empty state.
- **Limit what competes for attention:** few series per chart and few charts per view; group the tail into "Other".

## Interaction and keyboard behaviour (interactive charts)
- Everything a mouse user gets from hovering is also available on keyboard focus.
- Offer a "show as table" or equivalent toggle for every chart that carries data.
- Replace drag-only gestures (brush, pan, zoom) with buttons or labelled range inputs.
- Drill-down: Enter or Space drills in, and a visible Back control returns; announce the new level.
- Live or auto-updating charts provide a pause control and respect reduced-motion settings.
- Provide a text summary of the main finding for screen reader users, not only the raw data.

## Responsive behaviour
See `responsive-and-accessible-design.md` for chart behaviour per screen class: fewer series and
simpler labels on small screens, tap for detail, and the table alternative always available.
