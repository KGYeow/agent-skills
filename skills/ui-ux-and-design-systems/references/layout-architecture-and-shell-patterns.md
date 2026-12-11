# Application Layout Architecture and Shell Patterns

Design-level guidance for the structure that surrounds and organises every page of an application.
Code, routing and CSS belong to `frontend-development`.

Evidence note: pattern names below are descriptive labels for recurring arrangements, not industry
standards. Different teams use different names for the same structure. Judge a layout by its regions
and behaviour, not by its name. The strength labels (Requirement, Convention, Context-dependent,
Preference) are those defined in `SKILL.md`. Nothing here was validated by user testing; the
trade-offs are design judgment.

## 1. Shell versus page-level architecture

| Level | Owns | Changes |
|---|---|---|
| **Application shell** | Global navigation, sidebar, topbar, breadcrumb/page-header zone, main workspace, content canvas, footer, secondary navigation, responsive navigation behaviour | Rarely; shared by all pages; a shell change touches the whole product |
| **Page-level layout** | Page header content, sections, cards, tables, forms, charts, split and master-detail views, multi-column arrangements, full-width versus centred content | Per page type; varies within one shell |

How they work together:
- The shell decides the **space budget** (width and height left for content) and the **navigation
  model**. The page decides how to spend that budget.
- The shell must serve the widest and densest page the application will have (usually a data table
  or editor), not the average page. A shell that suits a dashboard but squeezes tables is a wrong shell.
- Pages must not compensate for shell weaknesses with local hacks (a second nav bar, a duplicated
  title). If several pages need the same workaround, change the shell.
- Keep the shell stable while the user moves between pages: navigation, global actions and account
  controls stay in the same place (Convention). Vary page layout by page type; do not force one
  page layout everywhere (`application-and-page-types.md`).

## 2. Shell regions

| Region | Purpose | Notes |
|---|---|---|
| Primary navigation | Move between modules/sections | Sidebar, topbar, rail or combination |
| Secondary navigation | Move within a module | Second sidebar, tab row, sub-menu, in-page nav |
| Topbar / app bar | Global tools: search, notifications, help, account, context switcher | Optional; see section 4 |
| Page header | Title, breadcrumb, status, description, page actions | Almost always needed (Convention); may be inline |
| Workspace | Everything right of/below navigation | Holds the canvas |
| Content canvas | The surface content sits on | Flat, tinted, inset or layered; see section 5 |
| Detail / utility panel | Properties, preview, help, activity | Docked or overlay |
| Footer | Legal, support, version | Usually omitted in dense applications |

## 3. Pattern catalog

Each pattern: structure, strengths, weaknesses, suited to. "Context-dependent" applies to all.

### 3.1 Sidebar-based

| Pattern | Structure | Strengths | Weaknesses | Suited to |
|---|---|---|---|---|
| **Full-height sidebar** | Fixed-width column from top to bottom of the viewport; workspace beside it | Room for many items and groups; always visible; stable | Costs 220-280px of width; can crowd narrow laptops | ERP, admin, SaaS with many modules |
| **Floating sidebar** | Sidebar detached from viewport edges with margin, radius, surface and shadow/border | Modern, light feel; clear separation from canvas | Margin and chrome waste space; edge-anchored hit targets are lost; can look decorative | Moderate-density SaaS, productivity tools |
| **Floating sidebar-card shell** | Floating sidebar as a card on a tinted background; often no topbar; breadcrumb and title sit in an inline page header | Maximum vertical space for content; calm, content-first | Global tools need another home (sidebar footer, page header, command palette); weak for apps needing persistent global search | Focused SaaS, CRM, project tools with few global actions |
| **Collapsible sidebar** | Sidebar toggles between expanded (icons + labels) and collapsed (icons only or hidden) | User chooses space; works for expert users | Collapsed icons need tooltips and recognisable icons; state must persist; two states to design and test | Apps with both navigation-heavy and workspace-heavy phases |
| **Expandable/collapsible navigation groups** | Groups or items expand in place | Handles hierarchy without a second panel | Deep nesting (over 2-3 levels) becomes a tree-view chore; long lists need scrolling | Many modules with sub-pages |
| **Compact icon rail** | Narrow (about 56-80px) column of icons, optionally with small labels | Maximises workspace; good for few, well-known destinations | Poor discoverability; fails with many or ambiguous destinations; needs labels or tooltips | Tools with 4-8 destinations, editors, tablets |
| **Sidebar with nested navigation** | Items with sub-items shown inline or in a flyout | Direct access to sub-pages | Flyouts that open on hover only fail keyboard and touch; deep trees get long | Mid-size hierarchies |
| **Sidebar with grouped sections** | Labelled groups (e.g. Operations, Reports, Settings) | Scannable; communicates domains; scales | Group labels need real domain meaning; too many groups defeat the purpose | Large products, role-based menus |
| **Sidebar + topbar** | Sidebar for navigation, topbar for global tools | Clear division of roles | Two chrome bands cost space; duplicated controls cause confusion | Apps with real global tools and many modules |
| **Sidebar + inline page header** | Sidebar only; page header carries breadcrumb, title and actions | Less chrome, more content | Global tools must fit elsewhere | Content-first apps |

### 3.2 Top-navigation

| Pattern | Structure | Strengths | Weaknesses | Suited to |
|---|---|---|---|---|
| **Full-width topbar** | Horizontal bar across the viewport with nav items | Full content width; familiar; works on all desktop widths | Limited item count (about 5-7 visible); deep hierarchy needs menus | Few top-level sections, public and customer-facing apps |
| **Minimal top navigation** | Logo, few links, account | Light, content-first | Does not scale; modules need a second mechanism | Small products, portals |
| **Topbar with dropdown navigation** | Items open menus of sub-pages | Scales to moderate hierarchy | Hover-only menus fail keyboard and touch; hides structure | Mid-size products |
| **Topbar with mega-menu** | Wide panel with grouped links | Exposes large structure at once | Heavy; needs careful grouping; hard on touch and small screens | Large catalogs, document or knowledge portals |
| **Top navigation + secondary sidebar** | Topbar for modules, sidebar for pages within the active module | Scales to large products; clear two-level model | Two navigation systems to learn; width cost of sidebar; state of both must be obvious | Suites with distinct modules (ERP, admin consoles) |
| **Top navigation + contextual page navigation** | Topbar global; tabs or a sub-header per section | Compact; matches shallow hierarchy | Tabs overflow when many | Moderate depth, section-based tools |
| **Topbar with integrated search, notifications, profile** | Global tools placed in the bar | Predictable location (Convention) | Crowding; priority on small screens | Any app with global tools |

### 3.3 Workspace-based

| Pattern | Structure | Strengths | Weaknesses | Suited to |
|---|---|---|---|---|
| **Full-width workspace** | Content spans all remaining width | Best for tables, grids, timelines, schedulers | Long line lengths on forms/text; lacks visual rest | Data-dense tools |
| **Centred content workspace** | Content in a max-width container (about 960-1280px) centred in the workspace | Comfortable reading and forms; calm | Wastes space on wide screens; bad for wide tables | Settings, forms, documents, dashboards of modest width |
| **Inset rounded-canvas shell (workspace frame)** | Workspace is a rounded, bordered or shadowed surface inset from the viewport edge, over a tinted or darker backdrop that also holds the navigation | Clear separation of navigation and content; distinctive; focuses attention | Inset margin and radius cost space and add chrome; scrolling and sticky elements need care at rounded corners; looks heavy on small screens | Moderate-density SaaS where content focus matters |
| **Floating workspace panel** | A content panel floating over a background, often one of several | Suits layered or modal-like work | Overlap, focus and stacking complexity | Tools with temporary panels |
| **Soft tinted application canvas** | Slightly tinted page background with white/raised content surfaces | Separates surfaces without heavy borders; reduces glare | Contrast between tint and surfaces must be real; tinting must not reduce text contrast | Most SaaS and business apps |
| **Layered content surfaces** | Canvas, then surface, then raised/overlay levels | Clear hierarchy of containment | Too many levels create nested cards | Dashboards, card-based apps |
| **Split-pane workspace** | Two or more resizable panes (list + detail, code + preview) | Efficient comparison and review | Narrow screens; needs resize and collapse behaviour | Inbox, records, developer tools |
| **Multi-panel workspace** | Rail + list + detail + inspector | Powerful for expert, high-frequency work | Complex; dense; steep learning curve; hard on small screens | Email-like tools, IDEs, design tools, ops consoles |
| **Editor-style workspace** | Toolbar, canvas, side panels | Matches creation tasks | Not for ordinary browsing apps | Document, flow, report, diagram editors |

### 3.4 Minimal-navigation

| Pattern | Notes |
|---|---|
| **No global topbar** | Valid when global tools are few or reachable elsewhere (sidebar footer, command palette, page header). Not valid when users need persistent global search, context switching or notifications within sight. |
| **Floating sidebar with inline breadcrumb header** | See floating sidebar-card shell. The page header carries breadcrumb, title and actions. |
| **Content-first layout** | Navigation recedes (rail, collapsed sidebar, hamburger on large screens). Hiding navigation on desktop hurts discoverability; reserve for task-focused views. |
| **Minimal navigation rail** | Few icons plus tooltips; see compact rail. |
| **Contextual navigation** | Links appear where relevant (record page tabs, related-item links). Works for relationship-driven apps, but cannot be the only navigation for a multi-module product. |
| **Page-level navigation instead of persistent global navigation** | Suits wizards, kiosks, mobile-first task apps, focused flows. Provide a clear way back to a home. |

### 3.5 Combined patterns

Combinations are formed by choosing, independently: primary navigation form, topbar presence,
canvas treatment, header treatment and secondary navigation. Evaluate the combination, not the parts.

| Combination | Structure | Good when | Watch out for |
|---|---|---|---|
| **Full-height sidebar + blended topbar on soft tinted canvas** | Sidebar full height; topbar shares the canvas colour (no hard border) and holds search/account; content on raised surfaces | Many modules plus real global tools; modern, light look | Topbar must remain distinguishable and scroll-safe; low contrast between "blended" bar and canvas can hide controls |
| **Inset rounded canvas + compact sidebar** | Narrow rail or collapsed sidebar; workspace is an inset rounded surface | Few destinations, content focus | Rail discoverability; inset cost on small screens |
| **Floating sidebar-card shell + inline breadcrumb header** | See 3.1 | Few global actions; content-first | Global tools homeless |
| **Collapsible sidebar + full-width workspace** | Expanded for navigation, collapsed for work | Data-dense work | Remember state per user; tooltips |
| **Top navigation + secondary sidebar** | See 3.2 | Suites with module/page hierarchy | Two navigation systems |
| **Sidebar + contextual header + full-width content** | Sidebar global; header shows page context and tabs | Record-centric apps | Header height eats viewport on laptops |
| **Navigation rail + multi-panel workspace** | Rail for modules; list/detail/inspector panes | Expert, high-frequency work | Complexity; not for occasional users |

Evaluate any new combination with section 8. A combination is justified only if each region has a
distinct job. Remove a region that duplicates another.

### 3.6 Application-type notes

Do not assume every type needs its own shell. Most business applications are served by a small set
(sidebar or top + secondary, with a full-width or centred workspace). Differences are mostly in
density, header content and workspace treatment.

| Type | Shell tendencies (Context-dependent) | Special needs |
|---|---|---|
| ERP | Full-height or top + secondary sidebar; full-width workspace; breadcrumb; context switcher (company, period) | Many modules, role-based menus, dense tables, multi-entity context visible |
| Admin dashboard | Sidebar with grouped sections; centred or full-width workspace | KPI area width; clear destructive-action zones |
| SaaS platform | Sidebar (collapsible) or floating sidebar; soft canvas; settings/billing area | Onboarding, workspace/tenant switcher, help |
| CMS | Sidebar plus editor-style workspace; preview panel | Publishing state always visible |
| Project management | Sidebar of projects/spaces; board/list/timeline views; detail drawer | View switcher in header; filters persistent |
| Data analytics | Slim nav; filter pane; wide canvas | Filters persistent; export; freshness |
| Developer tools | Rail + multi-panel; command palette | Keyboard-first; resizable panes |
| Document management | Sidebar tree + list + preview (split) | Folder context, breadcrumbs, bulk actions |
| Workflow / approval | Queue list + detail with decision bar; sidebar or top nav | Status and next action always visible |
| Productivity / collaboration | Sidebar of channels/spaces; thread or document pane | Unread/notification states; presence |

## 4. Header and breadcrumb architecture

A topbar is not always required. Decide where each job lives, then decide whether a bar is needed.

| Job | Options | Guidance |
|---|---|---|
| Global search | Topbar; sidebar top; command palette; page header | Persistent visible search suits large data sets; a command palette suits keyboard-centric apps but must be discoverable (Convention) |
| Account / profile | Topbar right; sidebar footer | Predictable location matters more than which location |
| Notifications | Topbar; sidebar; page header | Keep with account controls |
| Context switcher (tenant, company, period) | Topbar; sidebar top | Must be visible wherever data depends on it |
| Breadcrumb | Topbar; page header (above title); omitted | Show on deep hierarchies and detail pages; omit in flat apps. Place once, not both |
| Page title and description | Page header | Title always; description only when it adds value |
| Primary page action | Page header right; sticky bar for long forms | One primary action, visible (Convention) |
| Secondary actions | Overflow menu or secondary buttons in header | Avoid many equal-weight buttons |
| Page tabs | Below header | Peer views of one record |
| Mobile navigation | Menu button, drawer, bottom navigation | See section 9 |

Decision rule:
- Keep the topbar when several global tools need a persistent, visible home, or when top-level
  navigation lives there. Remove it when the tools can sit in the sidebar, page header or command
  palette without hurting discovery.
- Do not add a topbar because dashboard templates have one. Do not remove one that hosts real
  global needs.
- A page header sits inside the workspace and belongs to the page. A topbar belongs to the shell.
  Do not repeat title or breadcrumb in both.

## 5. Content canvas and workspace

| Approach | Use when | Avoid when | Notes |
|---|---|---|---|
| Full-viewport canvas | Dense tables, schedulers, editors, maps | Reading or form-heavy pages | Provide internal padding; avoid edge-to-edge text |
| Soft tinted canvas with raised surfaces | Mixed content; wanting separation without borders | Tint too close to surface colour or reducing text contrast | Verify contrast of text on every surface |
| Inset rounded workspace | Moderate density; distinctive focus | High density, small laptops, dense edges (tables running to edges) | Rounded corners clip sticky headers and scrollbars unless handled; keep margin small |
| Floating content surfaces (cards on canvas) | Grouped, independent content blocks | One continuous table or form | One level of cards is usually enough |
| Layered surface hierarchy | Clear containment (canvas, surface, overlay) | More than about three levels | Elevation should carry meaning, not decoration |
| Centred max-width container | Forms, settings, articles, modest dashboards | Wide tables, grids | About 960-1280px is a common range (Preference) |
| Full-width data workspace | Comparison-heavy tables | Long-line text | Allow horizontal scroll within a labelled region |
| Split content and detail | Review and triage | Small screens | Becomes list -> detail on small screens |

Evaluate each: content density, usable viewport, visual hierarchy, spacing, surface contrast, border
and shadow use, consistency across pages, responsive behaviour. Avoid decorative containers,
excess rounded cards, unnecessary shadows and nested surfaces. If a surface has no job (grouping,
separation, elevation for overlay), remove it. Treatment must support content.

## 6. Navigation hierarchy

- Limit primary navigation to the number users can scan: roughly up to 7-9 ungrouped items; group
  beyond that (Context-dependent heuristic).
- Limit depth to 2-3 levels. Beyond that, use search, hubs, or contextual links.
- Separate **global** navigation (modules, stable) from **contextual** navigation (record tabs,
  related items, filters). Do not mix them in one list.
- Show current location: active item state, breadcrumbs on deep pages, page title that matches the
  menu label.
- Role-based visibility: hide modules users cannot use; do not leave dead links.
- Persist user choices (collapse state, last module) where it helps.
- Use stable labels. Icons need labels or tooltips unless universally understood.
- Offer search or command navigation when destinations exceed what users can scan.

## 7. Layout decision framework

Inspect the existing project first (section 12). If an established design system fixes the shell,
use it and do not generate alternatives.

| Area | Questions |
|---|---|
| Application context | Type and purpose; users and roles; main workflows; how often users move between modules; complexity; desktop, tablet, mobile expectations |
| Navigation | How many primary sections; depth; global versus contextual; must navigation stay visible; sidebar, topbar, rail or combination; search or command access |
| Workspace and content | Density; table and form complexity; content width; simultaneous panels; centred or full-width; does an inset or floating canvas add value; available viewport |
| Visual design | Direction; density; surface hierarchy; border, radius, shadow; separation of navigation and workspace; consistency |
| Responsive | Desktop navigation; tablet adaptation; mobile transformation; collapse or drawer; reflow and overflow; touch needs |
| Technical | Framework and version; component library; existing shell and layout components; CSS and tokens; responsive utilities; conventions |

Quick heuristics (Context-dependent; test against the questions above):
- Many modules (over about 8) or long sessions: sidebar, grouped.
- Few sections (up to about 7), occasional users, public-facing: topbar.
- Large suites with module and page levels: topbar + secondary sidebar, or sidebar with nested groups.
- Very dense tables or editors: reduce chrome; collapsible sidebar or rail; full-width workspace.
- Few destinations and content focus: rail or floating sidebar, inline header.
- Form and reading heavy: centred workspace.
- Expert, high-frequency, multi-entity work: multi-panel, command palette, density control.
- Occasional or self-service users: simple, labelled, shallow navigation.

## 8. Comparative evaluation

When to compare: a new application shell or a significant redesign, and project constraints allow
it. Evaluate at least three materially different architectures (different navigation model or
workspace treatment, not three colour variants). Do not compare for minor page-level changes or when
a design system fixes the shell.

Criteria:

| Area | Assess |
|---|---|
| Navigation | Accessibility, hierarchy, ease of movement |
| Workspace | Content area and usable space |
| Information hierarchy | Clarity of structure and relationships |
| Usability | Fit to the main workflows |
| Responsiveness | Adaptability across screen sizes |
| Visual design | Consistency, balance, professional appearance |
| Scalability | Capacity for more modules and features |
| Implementation | Compatibility with the framework and library |

For each candidate give: pattern name; short description; main regions; advantages; disadvantages
and trade-offs; suitable scenarios; responsive considerations. Then give **one recommendation with
justification tied to the stated requirements**, and what would change the recommendation.
Do not pick by appearance or popularity. Mark inferred requirements as assumptions.

Compact format:

```
Candidate A - <name>: regions ...; + ...; - ...; fits ...; responsive ...
Candidate B - ...
Candidate C - ...
Recommendation: <one>, because <requirements>. Revisit if <condition>.
```

## 9. Responsive shell architecture

Design responsive behaviour with the shell, per screen class. Do not shrink the desktop layout.

| Aspect | Desktop (expanded) | Tablet (medium) | Mobile (compact) |
|---|---|---|---|
| Sidebar | Persistent, defined width; collapsible if useful | Collapsed to rail or overlay; user can expand | Drawer or overlay from a menu button; or bottom navigation for 3-5 key destinations |
| Topbar | Full height with all global tools | Fewer visible tools; rest in menu | Condensed; keep search and the one key action reachable |
| Workspace | Defined max or full width; standard spacing | Reduced spacing | Single column; minimum comfortable padding |
| Page header | Title, breadcrumb, actions in one band | Actions collapse to overflow | Title first; primary action visible; breadcrumb collapsed to "back" |
| Secondary nav | Second sidebar or tab row | Tabs | Scrollable tabs or select |
| Panels | Side-by-side | Collapsible panels | Sequential screens or sheets |
| Overflow | Table scroll in a labelled region | Same | Priority columns or stacked rows by task |
| Touch | Pointer-first, hover optional | Touch targets enlarged | Large targets (about 44px; WCAG 2.2 requires at least 24px, Requirement) |

Inset and floating shells need extra decisions: remove or reduce inset margin and rounded canvas
on compact screens, so content gets the space. State these decisions in the recommendation.
Persist drawer and collapse behaviour consistently.

## 10. Accessibility and usability of the shell

Requirements (design for them here; implementation belongs to `frontend-development`):
- Keyboard: every navigation control reachable and operable; logical tab order (navigation,
  header, content, in an order that matches visual order); a skip-to-content mechanism.
- Visible focus on every interactive element, including collapsed-rail icons.
- Semantic landmarks: navigation, banner/header, main, complementary; label multiple navigation
  regions distinctly (for example primary and breadcrumb).
- Menu behaviour that works by keyboard and touch, not hover only. Expandable groups expose state.
- Contrast: text and icons meet WCAG AA on tinted canvas and on blended topbars; active-item state
  does not rely on colour alone.
- Navigation labels are meaningful to screen readers; icon-only items have accessible names.
- Layout survives 200% text size and 400% zoom at 320px width; sidebar becomes drawer or
  stacks, no loss of function.
- Motion for collapse, drawers and transitions respects reduced-motion preferences.
- Focus management when drawers open/close is specified in the design.

## 11. Common mistakes and anti-patterns

- Choosing a shell by template popularity rather than by the structure of the application.
- Adding a topbar with nothing in it, or removing one that hosts needed global tools.
- Duplicating title or breadcrumb in topbar and page header.
- Two navigation systems with overlapping content and no clear roles.
- Icon-only navigation with ambiguous icons and no tooltips or labels.
- Hover-only menus and flyouts.
- Deep nested sidebars (over 3 levels) instead of search or hubs.
- Inset or rounded canvas on dense data apps that need every pixel; tables clipped by corners.
- Cards inside cards inside cards; shadows with no meaning.
- Tinted canvas with raised surfaces too close in value, so structure disappears; or tint that
  reduces text contrast.
- Hiding navigation on desktop in a multi-module product.
- Designing desktop only, then squeezing it; no tablet decision.
- Centred narrow container for wide tables; full-width long-line text.
- Changing the shell between modules without reason.
- Ignoring the existing project shell and proposing a replacement without investigation.
- Sticky headers stacked until little scroll area remains (topbar + page header + toolbar + table header).

## 12. Framework and component-library compatibility

Layout design and implementation are separate responsibilities. Before recommending a shell:
- Follow `framework-integration.md`: framework and version, UI library, existing layout and
  navigation components, theme and tokens, responsive utilities, CSS conventions.
- Check whether the framework already provides shell components (layout, drawer, app bar, sidebar,
  navigation menu) and whether they support the chosen behaviour (collapse, mini variant, responsive
  drawer, nested groups).
- Prefer reusing and composing existing components. Recommend custom components only when existing
  ones cannot reasonably meet the design; keep the library's accessibility and theming.
- Do not prescribe a framework or library. If the project uses none, say what capabilities the shell
  requires and let the project choose.
- If the preferred shell is costly in the existing stack, say so and present the nearest feasible
  alternative with its trade-off. Hand off implementation to `frontend-development`.
- Take colours, fonts, logos, topbar styling and corporate rules from the project's own branding and
  documentation. Never invent or import brand identity; tokens and themes follow
  `design-systems-and-theming.md`.

## 13. Practical examples (illustrative)

**A. ERP with 14 modules, daily expert users, dense tables.**
Candidates: (1) full-height grouped sidebar + slim topbar (context switcher, search) + full-width
workspace; (2) topbar for modules + secondary sidebar; (3) collapsible sidebar, no topbar, global
tools in header. Recommendation (1): many modules and a visible company/period context justify a
persistent sidebar and topbar; collapse option protects table width. Tablet: sidebar to rail;
mobile: drawer, tables show priority columns.

**B. SaaS project tool, 6 destinations, moderate density, content focus.**
Floating sidebar-card shell with inline breadcrumb header and a command palette for search; soft
tinted canvas, one level of cards. Global account controls in sidebar footer. Risk: notifications
placement; confirm with users. Mobile: drawer, inset removed.

**C. Admin console for a suite with distinct modules and sub-pages.**
Top navigation for modules + secondary sidebar for pages; centred container for settings and full
width for tables. Risk: two navigation systems; mitigate with clear active states in both.

**D. Document editor/workflow designer.**
Rail + multi-panel editor workspace with toolbar and inspector. Not suited to occasional users;
provide help and empty states.

**E. Review of an existing app.**
Findings pattern: duplicated breadcrumbs in topbar and header (Usability problem); icon-only rail
without names (Accessibility issue); inset canvas clipping table edges (Usability problem);
rounded-corner style choice (Preference, do not criticise).
