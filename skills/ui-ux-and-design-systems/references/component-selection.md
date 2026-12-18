# UI Component Taxonomy and Selection

Not exhaustive. Identify other components when the application needs them. Use the project's UI
library vocabulary and implementation where available (see `framework-integration.md`).

## Selection tests (apply to every choice)
1. What is the component's purpose, and what user problem does it solve?
2. Is it appropriate for this application category and this page?
3. Does it fit the information (type, structure, volume)?
4. Does it add interaction cost (extra clicks, hidden content, context loss)?
5. Is it accessible with keyboard and assistive technology?
6. Does it work on all supported screen sizes?
7. Does the existing UI framework provide a suitable implementation?
8. Would a simpler or different component serve better?

Prefer the simplest component that supports the task. Avoid:
- A modal for every interaction (use inline, a page, or a side panel for longer tasks).
- Cards where a compact table is more efficient for scanning and comparing.
- Accordions that hide information users need to compare at the same time.
- Dropdowns when there are few options users should see together (use radios/segmented control).
- Excess badges and colour for ordinary information.
- Complex navigation when a simple structure suffices.
- Carousels for important content; tabs for sequential steps; tooltips for essential information.

## A. Page structure and layout
Shell-level choices (sidebar, topbar, canvas, header placement, combinations) and comparing shells: see `layout-architecture-and-shell-patterns.md`. The rows below cover individual components.

| Component | Use when | Avoid / caution |
|---|---|---|
| Hero section | Public/landing pages needing a single message and CTA | Internal tools; heavy media hurting load and legibility |
| Page header (title, breadcrumb, status, primary actions) | Almost every page; orients and anchors actions | Overloaded with many equal-weight buttons |
| Page footer | Public sites, legal/support links; app footers only when needed | Persistent footers that eat vertical space in dense apps |
| Content container (max width) | Reading/form pages; keeps line length comfortable | Constraining wide data tables or dashboards unnecessarily |
| Grid / flex layouts, responsive columns | Aligning cards, widgets, form fields | Too many columns on narrow screens |
| Split / master-detail | Browsing a list with immediate detail (inbox, records) | Small screens: convert to list -> detail navigation |
| Dashboard / widget layout | Multiple KPIs/visuals; consider user-configurable only if needed | Customisation that adds complexity without demand |
| Multi-panel / full-screen layouts | Workspaces, editors, maps, schedulers | Hiding global navigation without a clear way back |

## B. Navigation
| Component | Use when | Avoid / caution |
|---|---|---|
| Top navigation bar | Few top-level sections (about 5-7), public sites, global tools (search, profile) | Many items; deep hierarchies |
| Sidebar (persistent/collapsible) | Many sections or modules, apps used for long sessions (ERP, admin) | Small screens (use drawer); unlabeled icon-only rails without tooltips |
| Navigation rail | Medium number of destinations, tablet/desktop compact nav | Many destinations or long labels |
| Navigation menus / dropdown menus | Grouping related destinations | Hover-only opening; deeply nested flyouts |
| Breadcrumbs | Deep hierarchies and detail pages | Flat sites; as the only navigation |
| Tabs | Switching peer views of the same context | Sequential steps; very many tabs; content users must compare |
| Pagination | Large sets where position and total matter; tables | Feeds where continuous reading suits infinite scroll |
| Load more / infinite scroll | Browsing feeds, discovery | Goal-directed lookup; footers unreachable; poor for accessibility without alternatives |
| Stepper | Ordered multi-step processes | Non-linear tasks |
| Command palette | Power users, many actions/pages, keyboard-centric tools | As the only route to features; must be discoverable |
| Context menus | Secondary row/item actions for power users | Hiding primary actions; no touch/keyboard alternative |
| Mobile navigation (drawer, bottom bar) | Small screens; bottom bar for 3-5 primary destinations | More than 5 bottom items |
| Footer navigation | Secondary/legal/support links | Primary navigation |
| Back / forward / "return to list" | Detail or flow pages; preserve list state | Breaking browser back behaviour |

## C. Actions
| Component | Guidance |
|---|---|
| Button | Primary (one per view/section), secondary, tertiary/text. Labels are verbs describing the outcome ("Save changes"). |
| Icon button | Only for universally understood icons or with tooltip/label; always an accessible name. |
| Floating action button | Single dominant creation action on mobile-style UIs; avoid in dense desktop tools. |
| Split button | Primary action with related alternatives. |
| Button group / segmented control | Mutually exclusive view modes or small option sets. |
| Link | Navigation. Buttons are for actions; do not blur them. |
| Action menu (overflow) | Secondary actions beyond 2-3 visible; keep common actions visible. |
| Destructive action | Distinct styling, separated from primary actions, with confirmation proportionate to severity and undo where possible. |
| Contextual actions | Close to their object (row actions, card actions); bulk toolbars appear on selection. |

## D. Forms and input
| Component | Use when | Avoid / caution |
|---|---|---|
| Text input | Short free text | Using it when constrained input exists (dates, numbers) |
| Textarea | Multi-line text; show size cues/character limits when relevant | |
| Number input / stepper | Quantities with bounds | Identifiers (phone, postcode) that are not numbers semantically |
| Search input | Finding items; clear button; submit or live depending on cost | |
| Select / dropdown | 5-15 options, space-constrained | Fewer than ~5 options (use radios); very long lists (use combobox) |
| Radio buttons | One choice among few, all visible | Many options |
| Checkboxes | Multiple selections or single opt-in | Immediate-effect settings (use switch) |
| Toggle switch | Immediate on/off setting | Form fields needing explicit save; ambiguous states |
| Multi-select / chips input | Several values from a set | Without a visible summary of selection |
| Combobox / autocomplete | Large or searchable option sets, free-form with suggestions | Without keyboard support or empty-result messaging |
| Slider / range | Approximate values where exactness is not critical | Precise values (pair with numeric input) |
| Date / time pickers, date range | Calendar context helps; offer typing and presets (last 7 days) | Birthdates far in the past via calendar-only; text entry should be allowed |
| File upload / drag-and-drop | Documents/images; always provide a button alternative; show progress, constraints, errors | Drag-only |
| Rich text editor | Formatted content authoring | Short plain text |
| Color picker | Design/theme tools | |
| Form groups, input addons | Grouping related fields; units/prefix/suffix | |
| Validation messages | Specific, adjacent, actionable, not colour-only | Generic "invalid input" |

Form principles: labels above fields by default (fast scanning, narrow screens); single column unless fields are short and tightly related; group logically; mark required or optional consistently; sensible defaults; helper text for format; do not use placeholders as labels; validate at the right moment; keep the primary action consistent and reachable.

## E. Data presentation
| Component | Use when | Avoid / caution |
|---|---|---|
| Card | Heterogeneous items to browse, visual summaries, entry points | Large uniform datasets needing comparison (use a table) |
| Data table | Comparing attributes across many records; scan, sort, filter | Few simple items; mobile without a plan |
| Advanced data grid | Editing, grouping, pinning, large datasets, export | Simple lists |
| List / list group | Simple sequences, settings rows, activity | Multi-attribute comparison |
| Tree view | Hierarchies (files, org, categories) | Flat data; very deep trees without search |
| Timeline | Chronological events (history, approvals) | Non-temporal data |
| Kanban board | Items moving through states; workflow overview | Large numbers of items per column without filters; no keyboard alternative |
| Calendar / scheduler | Date-based events, availability | Simple date selection |
| KPI card / statistic panel | Key figures with context (delta, period, target, trend) | Numbers without context; too many |
| Charts | Answering a question about trends, comparison, ranking, share, target, distribution or change; choose by question using `charts-and-data-visualisation.md` | Decoration, 3D, a chart where a KPI card or table answers faster; always label axes/units and provide a table alternative |
| Progress bar / indicator | Known progress (determinate) or unknown (indeterminate) | Faking progress |
| Avatar / profile panel | Identify people | Without name when identity matters |
| Status indicator | Record/workflow states: text label plus icon/colour | Colour-only; too many statuses (merge similar states) |
| Comparison table | Side-by-side options/features | |
| Expandable rows/sections | Secondary details revealed on demand | Information needed for the decision |

## F. Feedback and status
| Component | Use when | Notes |
|---|---|---|
| Inline alert / banner | Persistent, page- or section-level information (warning, system notice) | Keep dismissible only when safe; do not stack many |
| Toast / snackbar | Brief, non-critical confirmation after an action ("Saved") | Not for errors needing action; auto-dismiss must give enough time; accessible announcement; offer Undo where relevant |
| Badge / tag / chip | Short status, category, count, selected filters | Avoid colour proliferation |
| Tooltip | Brief clarification of an icon or truncated text | Never essential info; not on touch-only |
| Popover | Richer contextual content or small forms | Interactive content must be keyboard reachable |
| Spinner | Short unknown waits on a small area/action (< ~ a few seconds) | Not for full-page loads of known layout |
| Skeleton | Page/section load where layout is predictable | Not for tiny waits (flicker) |
| Progress feedback | Long operations with measurable progress, steps, or background jobs | Offer cancel and completion notification |
| Empty / error / success / warning states | See `interaction-and-states.md` | |
| Inline and validation feedback | Next to the source; also summarise on long forms | |

## G. Overlays and dialogs
| Component | Use when | Avoid |
|---|---|---|
| Modal dialog | Short, focused decision/task that must interrupt (confirm, small form) | Long forms, workflows, content users need to reference the page for |
| Confirmation dialog | Irreversible or high-impact actions, with specific wording ("Delete 3 invoices") and an action-named button | Routine actions (use undo instead) |
| Drawer / side panel | Detail preview or edit while keeping list context; filters | Narrow screens unless full-width |
| Popover / tooltip | See F | |
| Context menu | Secondary actions | Sole access to an action |
| Lightbox | Media viewing | |
| Command overlay | Quick action/search | |

Every overlay needs a clear title, dismiss options (close, Esc, cancel), and sensible focus behaviour; avoid stacking overlays.

## H. Content organisation
| Component | Use when | Avoid |
|---|---|---|
| Accordion / collapsible | Long, scannable, independent sections (FAQ, settings groups) | Content users must compare or all read |
| Tabs | Peer views | Sequential steps, deeply nested tabs |
| Disclosure / expandable section | Optional detail ("Advanced options") | Hiding required fields |
| Carousel | Supplementary browsing (galleries) | Critical content, auto-rotation |
| Image gallery | Browse media | |
| Table of contents / in-page nav | Long documents, docs | Short pages |
| Nested navigation | Docs and settings with hierarchy | More than 2-3 levels |
| Section divider / spacing | Group content | Dividers where spacing suffices |

## I. Specialised application components
| Component | Purpose and guidance |
|---|---|
| Filter panel | Facets/criteria; show active filters as removable chips with a clear-all; apply instantly for cheap queries or with an Apply button for expensive ones |
| Advanced search / query builder | Power users composing conditions; offer saved queries, readable summaries |
| Column selector, density toggle | Personalise dense tables |
| Bulk action toolbar | Appears on selection; shows count; scope "all matching" vs "this page" explicit |
| Approval timeline / workflow tracker | Show stages, owners, dates, current step, outcomes |
| Audit history / activity feed | Who, what, when, before/after; filterable; chronological |
| Notification center | Aggregated, actionable, markable as read; do not duplicate toasts |
| File browser / document viewer | Hierarchy, preview, metadata, permissions |
| Permission matrix | Roles x capabilities; sticky headers; bulk set; show inheritance |
| Organisation chart | Hierarchy visualisation with search and collapse |
| Scheduling interface | Time-based allocation; conflict feedback; keyboard alternatives |
| Analytics widgets, drill-down controls | Interactive summaries leading to detail; preserve filters on drill |
| Master-detail interface | List plus detail pane or drawer |
| Wizard / stepper flows | See page types |
| Inline editing | Fast edits in context with clear save/cancel and error handling |

## Output of a selection decision
State: the chosen component/pattern, the reason tied to task and content, one considered alternative with why it lost, key states and behaviour, responsive treatment, and the matching component in the project's UI library.
